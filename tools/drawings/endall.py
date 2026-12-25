"""Front and rear views for every vessel that does not have them yet."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import sys, json
sys.path.insert(0, _HERE)
from endkit import *  # noqa
from endviews import stabilizer, bilge_keel, winch_drums, raft  # noqa

CX = 500
ALL = {}


def lattice_end(x1, x2, y1, y2, color='#4A5A66'):
    """A lattice leg/tower seen from the end: two chords with X bracing."""
    w = x2 - x1
    o = [f'<rect x="{f(x1)}" y="{f(y1)}" width="{f(w)}" height="{f(y2-y1)}" fill="none" stroke="{N}" stroke-width="2.4"></rect>']
    step = max(10, w)
    y = y1
    br = []
    while y < y2:
        y3 = min(y + step, y2)
        br.append(f'M{f(x1)} {f(y)} L{f(x2)} {f(y3)} M{f(x2)} {f(y)} L{f(x1)} {f(y3)} M{f(x1)} {f(y3)} H{f(x2)}')
        y = y3
    o.append(f'<path d="{" ".join(br)}" fill="none" stroke="{N}" stroke-width="1.2"></path>')
    return ''.join(o)


def derrick_end(cx, ybot, ytop, wb, wt):
    pts = f'{f(cx-wb/2)},{f(ybot)} {f(cx+wb/2)},{f(ybot)} {f(cx+wt/2)},{f(ytop)} {f(cx-wt/2)},{f(ytop)}'
    n = 6
    br = []
    for i in range(n):
        ya, yb = ybot - (ybot - ytop) * i / n, ybot - (ybot - ytop) * (i + 1) / n
        wa, wbb = wb - (wb - wt) * i / n, wb - (wb - wt) * (i + 1) / n
        br.append(f'M{f(cx-wa/2)} {f(ya)} L{f(cx+wbb/2)} {f(yb)} M{f(cx+wa/2)} {f(ya)} L{f(cx-wbb/2)} {f(yb)} M{f(cx-wbb/2)} {f(yb)} H{f(cx+wbb/2)}')
    return (f'<polygon points="{pts}" fill="none" stroke="{N}" stroke-width="2.6"></polygon>'
            f'<path d="{" ".join(br)}" fill="none" stroke="{N}" stroke-width="1"></path>'
            f'<rect x="{f(cx-wt/2-4)}" y="{f(ytop-8)}" width="{f(wt+8)}" height="8" fill="{GREY}" {S} stroke-width=".8"></rect>')


def crane_end(px, pyb, pyt, tx, ty, color='#E2B13C', hw=22):
    return (f'<rect x="{f(px-5)}" y="{f(pyt)}" width="10" height="{f(pyb-pyt)}" fill="{GREY}" {S} stroke-width=".8"></rect>'
            f'<rect x="{f(px-hw/2)}" y="{f(pyt-14)}" width="{hw}" height="16" fill="{color}" {S} stroke-width="1.2"></rect>'
            f'<line x1="{f(px)}" y1="{f(pyt-8)}" x2="{f(tx)}" y2="{f(ty)}" stroke="{N}" stroke-width="5"></line>'
            f'<line x1="{f(px)}" y1="{f(pyt-8)}" x2="{f(tx)}" y2="{f(ty)}" stroke="{color}" stroke-width="2.6"></line>'
            f'<g class="sk-hook" style="transform-origin: {f(tx)}px {f(ty)}px"><line x1="{f(tx)}" y1="{f(ty)}" x2="{f(tx)}" y2="{f(ty+34)}" stroke="{N}" stroke-width=".8"></line>'
            f'<path d="M{f(tx-4)} {f(ty+34)} h8 l-2 5 h-4 Z" fill="{N}"></path></g>')


def helideck_end(cx, y, w):
    return (f'<rect x="{f(cx-w/2)}" y="{f(y)}" width="{f(w)}" height="5" fill="{GREY}" {S} stroke-width=".8"></rect>'
            f'<path d="M{f(cx-w/2+8)} {f(y+5)} L{f(cx)} {f(y+18)} L{f(cx+w/2-8)} {f(y+5)}" fill="none" stroke="{GREY}" stroke-width="2"></path>'
            f'<g class="sk-hl" stroke="#2E7D4F" stroke-width="1.4">' + ''.join(f'<line x1="{f(x)}" y1="{f(y-3)}" x2="{f(x)}" y2="{f(y)}"></line>' for x in frange(cx - w / 2 + 2, cx + w / 2 - 2, 8)) + '</g>')


def ff_ramp(cx, yd, w=40):
    """Free-fall lifeboat on its stern ramp, seen from astern (bow pointing at us, slightly down)."""
    return (f'<g stroke="{GREY}" stroke-width="3"><line x1="{f(cx-w*.45)}" y1="{f(yd-14)}" x2="{f(cx-w*.45)}" y2="{f(yd)}"></line><line x1="{f(cx+w*.45)}" y1="{f(yd-14)}" x2="{f(cx+w*.45)}" y2="{f(yd)}"></line>'
            f'<line x1="{f(cx-w*.65)}" y1="{f(yd-14)}" x2="{f(cx+w*.65)}" y2="{f(yd-14)}"></line></g>'
            + lifeboat_end(cx, yd - 14 - w * .9, w, davit=0))


def std(key, face, *, wl=236, half=110, yd=196, yk=314, bilge=14, dr=0, flare=0, top=HULL, bottom=BOTTOM,
        aft=True, hw=120, tiers=5, th=24, hb=None, whw=None, wing=None, whh=24, fun=(40, 28, '#B8441A'), fun_dx=0,
        cross=40, mastx=0, bulb=(290, 24), thr=(), anch=(206, 64), name='', port='',
        props=((0, 278, 28),), rudders=((0, 246, 314, 10),), nozzles=False, lb=None, cargo=None, deck=None,
        extra=None, stab=None, house_on=True, foam=True, hc=None):
    front = face == 'front'
    sg = 1 if front else -1
    v = View(key + ('F' if front else 'R'), face, wl)
    hb = hb or yd
    htop = hb - tiers * th
    whw = whw or hw
    wing = wing or whw / 2 + 6
    wtop = htop - whh
    g = dict(cx=CX, wl=wl, half=half, yd=yd, yk=yk, htop=htop, wtop=wtop, hw=hw, whw=whw, wing=wing, front=front, sg=sg, hb=hb, th=th)

    def sup():
        o = []
        if fun:
            o.append(funnel(CX + fun_dx * sg, wtop, fun[0], fun[1], band=fun[2]))
        o.append(house(CX, hb, hw, tiers, th))
        o.append(wheelhouse(CX, htop, whw, whh, wing, front=front))
        if cross is not None:
            o.append(mast(CX + mastx * sg, wtop - 4, wtop - 32, cross=cross))
        if lb == 'davit':
            for s2 in (-1, 1):
                o.append(lifeboat_end(CX + s2 * (hw / 2 + 16), htop + th * .55, 26, davit=s2))
        return ''.join(o)

    c = cargo(g) if cargo else ''
    s_ = sup() if house_on else ''
    if hc:
        s_ = s_.replace(HOUSE, hc)
    if (front and aft) or (not front and not aft):
        v.add(s_, c)
    else:
        v.add(c, s_)
    v.add(hull(v, CX, yd, yk, half, bilge, dr=dr, flare=flare, top=top, bottom=bottom))
    if stab:
        for s2 in (-1, 1):
            v.add(stabilizer(CX, half, stab, s2))
    if front:
        v.add(bow_face(CX, yd, wl, yk, half, bulb=bulb))
        for (ty, th_) in thr:
            v.add(tunnel(CX, ty, th_, 8))
        if anch:
            v.add(anchor(CX - anch[1], anch[0], 1), anchor(CX + anch[1], anch[0], 1, flip=True))
        v.add(bulwark(CX, yd, half, 8, flare=flare, color=top if top != HOUSE else LGREY))
        if foam:
            v.add(foam_bow(CX, wl, half))
    else:
        v.add(transom(CX, yd, min(wl - 4, yd + 40), half, name or None, port or None))
        for (dx, py, r) in props:
            if nozzles:
                v.add(nozzle_end(CX + dx, py, r))
            v.add(prop_end(CX + dx, py, r, rot=20 if dx >= 0 else -20))
        for (dx, y1, y2, w) in rudders:
            v.add(rudder_end(CX + dx, y1, y2, w))
        v.add(rail(CX - half + 4, CX + half - 4, yd, 8))
        if lb == 'ff':
            v.add(ff_ramp(CX, yd))
        if foam:
            v.add(foam_stern(CX, wl, half))
    if deck:
        v.add(deck(g))
    if extra:
        v.add(extra(g))
    v.add(v.sides())
    return v, g


def both(sid, fn):
    ALL[sid] = {face: fn(face) for face in ('front', 'rear')}


def S_(v, *spots):
    for sp in spots:
        if sp is None:
            continue
        n, x, y, w, h = sp[:5]
        dot = sp[5] if len(sp) > 5 else None
        ex = sp[6] if len(sp) > 6 else {}
        v.spot(n, x, y, w, h, dot=dot, **ex)
    return v


def EX(ch, p):
    return {'ch': ch, 'p': p}


# ======================================================================= CARGO
def bulk(face):
    def cargo(g):
        if not g['front']:
            return ''
        return (f'<rect x="{CX-58}" y="178" width="6" height="18" fill="{GREY}" {S} stroke-width=".8"></rect><rect x="{CX+52}" y="178" width="6" height="18" fill="{GREY}" {S} stroke-width=".8"></rect>'
                f'<path d="M{CX-62} 180 L{CX-52} 168 H{CX+52} L{CX+62} 180 Z" fill="#C55A2A" {S} stroke-width="1.2"></path>'
                + ''.join(f'<line x1="{x}" y1="170" x2="{x}" y2="179" stroke="#8E3A1F"></line>' for x in range(CX - 40, CX + 44, 16)))

    def deck(g):
        if g['front']:
            return (f'<path d="M{CX-116} 196 V182 L{CX} 178 L{CX+116} 182 V196 Z" fill="{HULL}" {S} stroke-width="1.2"></path>' + winch_drums(CX, 172, 7, 40))
        return ''
    v, g = std('blk', face, wl=226, half=116, yd=196, yk=312, bilge=12, hw=120, tiers=5, th=22, cargo=cargo, deck=deck,
               bulb=(286, 24), name='BULK TRADER', port='MAJURO', lb='ff', props=((0, 272, 30),), rudders=((0, 240, 312, 12),))
    f_ = g['front']
    S_(v, (6, CX - 60, g['htop'], 120, 196 - g['htop'], [CX + 42, g['htop'] + 30]),
       (7, CX - 22, g['wtop'] - 30, 44, 30, [CX - 26, g['wtop'] - 14]),
       (1, CX - 62, 166, 124, 14, [CX - 30, 172]) if f_ else None,
       (11, CX - 116, 178, 232, 18, [CX + 88, 188]) if f_ else None,
       (12, CX - 26, 260, 52, 52, [CX, 288]) if f_ else None,
       (13, CX - 26, 140, 52, 56, [CX + 30, 160]) if not f_ else None,
       (9, CX - 32, 242, 64, 62, [CX + 34, 296]) if not f_ else None,
       (10, CX - 7, 238, 14, 76, [CX, 318]) if not f_ else None)
    return v


both('bulk', bulk)


def vlcc(face):
    def cargo(g):
        o = ''
        if g['front']:
            o += (f'<g stroke="{GREY}" stroke-width="3">' + ''.join(f'<line x1="{x}" y1="196" x2="{x}" y2="168"></line>' for x in (CX - 70, CX + 70)) + '</g>'
                  + ''.join(f'<rect x="{x-5}" y="160" width="10" height="9" rx="2" fill="#C2412B" {S} stroke-width=".8"></rect>' for x in (CX - 70, CX + 70)))
        tx = CX + 90 * g['sg']
        o += crane_end(CX + 60 * g['sg'], 196, 140, tx + 40 * g['sg'], 118, color='#4A5A66')
        return o

    def deck(g):
        if g['front']:
            return f'<path d="M{CX-124} 196 V182 L{CX} 178 L{CX+124} 182 V196 Z" fill="{HULL}" {S} stroke-width="1.2"></path>' + winch_drums(CX, 172, 7, 44)
        return ''
    v, g = std('vlc', face, wl=236, half=124, yd=196, yk=316, bilge=10, hw=130, tiers=5, th=22, cargo=cargo, deck=deck,
               bulb=(292, 26), name='OCEAN GIANT', port='MONROVIA', lb='ff', props=((0, 280, 32),), rudders=((0, 244, 316, 12),))
    f_, sg = g['front'], g['sg']
    S_(v, (9, CX - 65, g['htop'], 130, 196 - g['htop'], [CX - 40, g['htop'] + 26]),
       (6, min(CX + 60 * sg, CX + 130 * sg) - 6, 104, 82, 92, [CX + 128 * sg, 150]),
       (8, CX - 76, 156, 12, 40, [CX - 70, 148]) if f_ else None,
       (15, CX - 124, 178, 248, 18, [CX + 96, 188]) if f_ else None,
       (14, CX - 28, 264, 56, 54, [CX, 292]) if f_ else None,
       (11, CX - 34, 246, 68, 66, [CX + 36, 302]) if not f_ else None,
       (12, CX - 7, 240, 14, 78, [CX, 320]) if not f_ else None)
    return v


both('vlcc', vlcc)


def lng(face):
    def cargo(g):
        # spherical tanks stick up high above the deck: the tank covers hide the house from ahead
        o = (f'<path d="M{CX-96} 196 V150 A96 70 0 0 1 {CX+96} 150 V196 Z" fill="#D9D2C3" {S} stroke-width="1.6"></path>'
             f'<path d="M{CX-96} 160 H{CX+96}" stroke="#B8441A" stroke-width="3"></path>'
             f'<rect x="{CX-12}" y="74" width="24" height="12" fill="#C9D3DA" {S} stroke-width="1"></rect><rect x="{CX-4}" y="66" width="8" height="8" fill="#C2412B" {S} stroke-width=".8"></rect>')
        return o

    def deck(g):
        if g['front']:
            return f'<path d="M{CX-110} 196 V182 L{CX} 178 L{CX+110} 182 V196 Z" fill="{HULL}" {S} stroke-width="1.2"></path>' + winch_drums(CX, 172, 7, 40)
        return ''
    v, g = std('lng', face, wl=228, half=110, yd=196, yk=312, bilge=14, hw=120, tiers=5, th=24, hb=196, cargo=cargo, deck=deck,
               bulb=(284, 24), name='ARCTIC LNG', port='HAMILTON', lb='ff', fun=(36, 30, '#2F5468'), props=((0, 274, 30),), rudders=((0, 240, 312, 12),))
    f_ = g['front']
    S_(v, (2, CX - 96, 80, 192, 116, [CX - 60, 130]),
       (3, CX - 14, 64, 28, 24, [CX + 26, 76]),
       (6, CX - 70, g['wtop'], 140, 50, [CX + 70, g['wtop'] + 12]) if not f_ else (6, CX - 70, g['wtop'], 140, 26, [CX + 76, g['wtop'] + 14]),
       (7, CX - 20, g['wtop'] - 30, 40, 30, [CX - 26, g['wtop'] - 16]),
       (13, CX - 110, 178, 220, 18, [CX + 80, 188]) if f_ else None,
       (12, CX - 26, 258, 52, 52, [CX, 286]) if f_ else None,
       (9, CX - 32, 242, 64, 62, [CX + 34, 296]) if not f_ else None,
       (10, CX - 7, 238, 14, 76, [CX, 318]) if not f_ else None)
    return v


both('lng', lng)


def reefer(face):
    def cargo(g):
        sg = g['sg']
        o = crane_end(CX - 72 * sg, 196, 130, CX - 130 * sg, 108, color='#E2B13C') + crane_end(CX + 72 * sg, 196, 130, CX + 130 * sg, 108, color='#E2B13C')
        if g['front']:
            o += (f'<path d="M{CX-58} 182 L{CX-50} 172 H{CX+50} L{CX+58} 182 Z" fill="#2F5468" {S} stroke-width="1.2"></path><rect x="{CX-56}" y="182" width="112" height="14" fill="{GREY}" {S} stroke-width=".8"></rect>'
                  + containers(CX, 172, 4, 1, 26, 22, seed=2).replace('#B8441A', '#F3F0E8').replace('#C9A34E', '#F3F0E8'))
        return o

    def deck(g):
        if g['front']:
            return f'<path d="M{CX-104} 196 V182 L{CX} 178 L{CX+104} 182 V196 Z" fill="#F3F0E8" {S} stroke-width="1.2"></path>' + winch_drums(CX, 172, 7, 38)
        return ''
    v, g = std('rfr', face, wl=224, half=104, yd=196, yk=306, bilge=16, top='#F3F0E8', hw=110, tiers=4, th=24, cargo=cargo, deck=deck,
               bulb=(280, 22), name='POLAR FRUIT', port='NASSAU', lb='ff', props=((0, 270, 28),), rudders=((0, 238, 306, 11),))
    f_, sg = g['front'], g['sg']
    S_(v, (7, CX - 55, g['htop'], 110, 196 - g['htop'], [CX + 34 * sg, g['htop'] + 30]),
       (3, CX + 72 * sg - (60 if sg > 0 else 0), 100, 64, 96, [CX + 130 * sg, 150]),
       (4, CX - 52, 150, 104, 22, [CX - 26, 160]) if f_ else None,
       (2, CX - 58, 172, 116, 10, [CX + 30, 178]) if f_ else None,
       (12, CX - 104, 178, 208, 18, [CX - 84, 188]) if f_ else None,
       (11, CX - 24, 256, 48, 48, [CX, 282]) if f_ else None,
       (9, CX - 30, 242, 60, 58, [CX + 32, 292]) if not f_ else None,
       (10, CX - 7, 236, 14, 72, [CX, 312]) if not f_ else None)
    return v


both('reefer', reefer)


def roro(face):
    def cargo(g):
        if g['front']:
            return ''
        # trailers parked on the weather deck, seen from behind
        return ''.join(f'<rect x="{x}" y="128" width="34" height="34" fill="{c}" {S} stroke-width="1"></rect><rect x="{x+3}" y="162" width="28" height="4" fill="{GREY}"></rect>'
                       for x, c in ((CX - 112, '#B8441A'), (CX + 78, '#2F5468')))

    def deck(g):
        if g['front']:
            return ''
        return (f'<rect x="{CX-74}" y="172" width="148" height="58" fill="#6F7F89" {S} stroke-width="1.4"></rect>'
                + ''.join(f'<line x1="{x}" y1="174" x2="{x}" y2="228" stroke="#0B2233" stroke-opacity=".35"></line>' for x in range(CX - 64, CX + 74, 12))
                + ''.join(f'<circle cx="{x}" cy="229" r="3" fill="#C9A34E" {S} stroke-width=".6"></circle>' for x in (CX - 56, CX - 18, CX + 18, CX + 56)))
    v, g = std('ror', face, wl=238, half=116, yd=166, yk=312, bilge=18, top='#F3F0E8', hw=230, tiers=3, th=22, whw=150, wing=120,
               cargo=cargo, deck=deck, bulb=(290, 24), thr=((256, 60),), anch=(184, 74), name='', props=((-44, 282, 26), (44, 282, 26)),
               rudders=((-44, 250, 314, 10), (44, 250, 314, 10)), lb='davit', fun=(70, 30, '#2F5468'), stab=None)
    f_ = g['front']
    S_(v, (8, CX - 115, g['wtop'], 230, 166 - g['wtop'], [CX - 60, g['htop'] + 14]),
       (7, CX - 35, g['wtop'] - 32, 70, 30, [CX + 30, g['wtop'] - 16]),
       (9, CX - 60, 246, 120, 20, [CX + 50, 256]) if f_ else None,
       (12, CX - 26, 264, 52, 52, [CX, 290]) if f_ else None,
       (1, CX - 74, 172, 148, 58, [CX + 40, 200]) if not f_ else None,
       (5, CX - 114, 124, 40, 44, [CX - 94, 146]) if not f_ else None,
       (10, CX + 16, 256, 56, 54, [CX + 64, 306]) if not f_ else None,
       (11, CX - 50, 248, 12, 68, [CX - 44, 318]) if not f_ else None)
    return v


both('roro', roro)


def heavylift(face):
    """Semi-submersible heavy-lift ship with a jack-up rig as cargo: low open deck, house forward."""
    def cargo(g):
        o = ''.join(lattice_end(x, x + 22, 20, 196) for x in (CX - 120, CX + 98))
        o += f'<rect x="{CX-140}" y="150" width="280" height="34" fill="#D9D2C3" {S} stroke-width="1.6"></rect><rect x="{CX-140}" y="166" width="280" height="18" fill="#8E9CA5"></rect>'
        o += f'<g fill="#8E6F4E" {S} stroke-width=".8">' + ''.join(f'<rect x="{x}" y="184" width="16" height="12"></rect>' for x in range(CX - 120, CX + 120, 30)) + '</g>'
        return o

    def deck(g):
        if g['front']:
            return ''
        return ''.join(f'<rect x="{x}" y="160" width="24" height="36" fill="#E2B13C" {S} stroke-width="1.2"></rect>' for x in (CX - 128, CX + 104))
    v, g = std('hvl', face, wl=236, half=128, yd=196, yk=300, bilge=10, top='#E2B13C', aft=False, hw=180, tiers=3, th=22, hb=196,
               whw=150, wing=124, cargo=cargo, deck=deck, bulb=None, thr=((256, 64),), anch=(208, 80), fun=None, cross=36,
               props=((-50, 270, 24), (50, 270, 24)), rudders=((-50, 240, 300, 10), (50, 240, 300, 10)))
    f_ = g['front']
    S_(v, (6, CX - 90, g['wtop'], 180, 196 - g['wtop'], [CX + 60, g['htop'] + 30]) if f_ else (6, CX - 75, g['wtop'], 150, 50, [CX + 50, g['wtop'] + 10]),
       (2, CX - 120, 18, 240, 132, [CX - 70, 100]) if not f_ else (2, CX - 120, 18, 240, 40, [CX - 109, 40]),
       (8, CX - 64, 246, 128, 20, [CX + 54, 256]) if f_ else None,
       (7, CX - 92, 196, 24, 26, [CX - 80, 216]) if f_ else None,
       (4, CX - 128, 156, 30, 40, [CX - 116, 150]) if not f_ else None,
       (3, CX - 120, 184, 240, 12, [CX + 60, 190]) if not f_ else None,
       (9, CX + 24, 246, 52, 48, [CX + 74, 292]) if not f_ else None,
       (10, CX - 56, 240, 12, 60, [CX - 50, 306]) if not f_ else None)
    return v


both('heavylift', heavylift)


def cattle(face):
    def cargo(g):
        sg = g['sg']
        o = (f'<rect x="{CX-100}" y="120" width="200" height="76" fill="#C9D3DA" {S} stroke-width="1.4"></rect>'
             + ''.join(f'<rect x="{CX-92}" y="{y}" width="184" height="12" fill="#5E6E79"></rect>' for y in (128, 152, 176))
             + ''.join(f'<rect x="{x}" y="112" width="14" height="10" fill="{GREY}" {S} stroke-width=".7"></rect>' for x in range(CX - 90, CX + 90, 30)))
        o += f'<rect x="{CX+60*sg-10}" y="70" width="20" height="50" rx="4" fill="#F3F0E8" {S} stroke-width="1.2"></rect><path d="M{CX+60*sg-10} 112 L{CX+60*sg} 122 L{CX+60*sg+10} 112" fill="#F3F0E8" {S} stroke-width="1"></path>'
        return o
    v, g = std('cat', face, wl=232, half=104, yd=196, yk=310, bilge=14, top='#C9D3DA', bottom='#B8441A', hw=110, tiers=5, th=22,
               cargo=cargo, bulb=(284, 22), name='', props=((0, 274, 28),), rudders=((0, 240, 310, 11),), lb='davit', cross=36)
    f_, sg = g['front'], g['sg']
    S_(v, (6, CX - 55, g['wtop'], 110, 30, [CX - 40, g['wtop'] + 12]),
       (7, CX - 20, g['wtop'] - 30, 40, 30, [CX + 26, g['wtop'] - 16]),
       (1, CX - 100, 124, 200, 72, [CX - 70, 170]),
       (4, CX - 92, 110, 184, 12, [CX - 30, 116]),
       (3, CX + 60 * sg - 12, 68, 24, 54, [CX + 60 * sg, 86]),
       (11, CX - 84, g['htop'] + 8, 26, 34, [CX - 71, g['htop'] + 46]),
       (12, CX - 24, 258, 48, 48, [CX, 284]) if f_ else None,
       (9, CX - 30, 246, 60, 56, [CX + 32, 296]) if not f_ else None,
       (10, CX - 7, 238, 14, 74, [CX, 316]) if not f_ else None)
    return v


both('cattle', cattle)


def pctc(face):
    def deck(g):
        if g['front']:
            return ''
        return (f'<rect x="{CX+76}" y="140" width="44" height="90" fill="#8E9CA5" {S} stroke-width="1.4"></rect>'
                + ''.join(f'<line x1="{CX+76}" y1="{y}" x2="{CX+120}" y2="{y}" stroke="#0B2233" stroke-opacity=".4"></line>' for y in range(150, 230, 12)))
    v, g = std('pct', face, wl=244, half=124, yd=60, yk=314, bilge=16, top='#F3F0E8', aft=False, hw=110, tiers=0, th=1, hb=60,
               whw=110, wing=118, whh=22, fun=None, cross=None, bulb=(292, 24), thr=((262, 60),), anch=(220, 80), deck=deck,
               props=((0, 282, 30),), rudders=((0, 250, 316, 11),), lb=None)
    v.add(f'<path d="M{CX-124} 236 H{CX+124}" stroke="#1C3A4F" stroke-width="6" clip-path="url(#hc{v.k})"></path>')
    v.add(''.join(f'<rect x="{x}" y="70" width="20" height="10" fill="#8E9CA5" {S} stroke-width=".8"></rect>' for x in (CX - 110, CX + 90)))
    if not g['front']:
        v.add(funnel(CX - 40, 60, 30, 22, band='#B8441A'), ff_ramp(CX + 60, 60, 34))
    f_ = g['front']
    S_(v, (8, CX - 60, 36, 120, 24, [CX - 40, 46]),
       (12, CX - 114, 66, 228, 16, [CX + 100, 74]),
       (14, CX - 60, 252, 120, 20, [CX + 50, 262]) if f_ else None,
       (13, CX - 26, 266, 52, 52, [CX, 292]) if f_ else None,
       (3, CX + 76, 140, 44, 90, [CX + 98, 186]) if not f_ else None,
       (9, CX - 56, 36, 32, 24, [CX - 40, 30]) if not f_ else None,
       (10, CX + 40, 20, 40, 40, [CX + 60, 14]) if not f_ else None,
       (2, CX - 32, 250, 64, 64, [CX + 34, 304]) if not f_ else None,
       (1, CX - 7, 246, 14, 72, [CX, 322]) if not f_ else None)
    return v


both('pctc', pctc)


def lpg(face):
    def cargo(g):
        # only the domes stand on deck; the tanks in the hull are drawn as dashed lines (finedetail.py)
        o = ''.join(f'<rect x="{x-8}" y="158" width="16" height="38" fill="#C9D3DA" {S} stroke-width="1"></rect><rect x="{x-4}" y="150" width="8" height="8" fill="#C2412B" {S} stroke-width=".8"></rect>' for x in (CX - 40, CX + 40))
        o += f'<rect x="{CX+70*g["sg"]-3}" y="70" width="6" height="126" fill="{GREY}" {S} stroke-width=".8"></rect>'
        return o

    def deck(g):
        if g['front']:
            return f'<path d="M{CX-100} 196 V180 L{CX} 176 L{CX+100} 180 V196 Z" fill="{HULL}" {S} stroke-width="1.2"></path>' + winch_drums(CX, 170, 7, 36)
        return ''
    v, g = std('lpc', face, wl=232, half=100, yd=196, yk=306, bilge=14, hw=110, tiers=4, th=22, cargo=cargo, deck=deck, bulb=(282, 22),
               name='GAS ROYAL', port='SINGAPORE', lb='ff', props=((0, 272, 28),), rudders=((0, 238, 306, 11),))
    f_, sg = g['front'], g['sg']
    S_(v, (10, CX - 55, g['wtop'], 110, 50, [CX + 44, g['wtop'] + 34]),
       (3, CX - 72, 208, 144, 84, [CX - 44, 254]),
       (4, CX + 30, 148, 20, 32, [CX + 40, 142]) if f_ else None,
       (8, CX + 70 * sg - 6, 66, 12, 50, [CX + 70 * sg + 14 * sg, 74]),
       (14, CX - 24, 256, 48, 48, [CX, 282]) if f_ else None,
       (12, CX - 24, 140, 48, 56, [CX + 30, 158]) if not f_ else None,
       (2, CX - 30, 244, 60, 56, [CX + 32, 292]) if not f_ else None,
       (1, CX - 7, 236, 14, 72, [CX, 312]) if not f_ else None)
    return v


both('lpg', lpg)

# ================================================================== PASSENGER
BALC = '#2F5468'


def cruise(face):
    def cargo(g):
        o = ''
        # tall white superstructure with balcony rows
        o += f'<rect x="{CX-116}" y="70" width="232" height="126" fill="#F3F0E8" {S} stroke-width="1.4"></rect>'
        o += ''.join(f'<rect x="{CX-112}" y="{y}" width="224" height="8" fill="{BALC}"></rect><rect x="{CX-112}" y="{y+6}" width="224" height="2" fill="#C9D3DA"></rect>' for y in range(78, 150, 12))
        o += f'<rect x="{CX-116}" y="150" width="232" height="46" fill="#F3F0E8" {S} stroke-width="1.2"></rect>'
        o += ''.join(f'<rect x="{x}" y="158" width="20" height="26" fill="#1C3A4F"></rect>' for x in range(CX - 104, CX + 100, 28))
        o += f'<rect x="{CX-90}" y="56" width="180" height="14" fill="#7FB8D9" {S} stroke-width="1"></rect>'
        o += funnel(CX, 56, 60, 30, band='#1C3A4F', pipes=3)
        if g['front']:
            o += (f'<rect x="{CX-124}" y="60" width="248" height="12" fill="#F3F0E8" {S} stroke-width="1.2"></rect><path d="M{CX-118} 62 H{CX+118} V70 H{CX-118} Z" fill="#1C3A4F"></path>'
                  f'<circle cx="{CX-120}" cy="76" r="3.4" fill="#3FA36B" {S} stroke-width=".8"></circle><circle cx="{CX+120}" cy="76" r="3.4" fill="#D0453A" {S} stroke-width=".8"></circle>')
        for s2 in (-1, 1):
            o += lifeboat_end(CX + s2 * 128, 150, 26, davit=s2)
        return o
    v, g = std('crs', face, wl=244, half=118, yd=196, yk=314, bilge=22, top='#F3F0E8', house_on=False, cargo=cargo,
               bulb=(292, 24), thr=((256, 64), (272, 60)), anch=(214, 72), stab=290, name='CORAL QUEEN', port='NASSAU',
               props=((-48, 284, 24), (48, 284, 24)), rudders=((-48, 254, 316, 10), (48, 254, 316, 10)))
    v.add(f'<path d="M{CX-118} 204 H{CX+118}" stroke="#2F5468" stroke-width="4" clip-path="url(#hc{v.k})"></path>')
    f_ = g['front']
    S_(v, (1, CX - 112, 78, 224, 70, [CX - 60, 104]),
       (6, CX - 116, 150, 232, 46, [CX + 60, 172]),
       (5, CX - 30, 24, 60, 32, [CX + 36, 36]),
       (3, CX - 90, 54, 180, 16, [CX - 70, 62]),
       (2, CX - 144, 140, 32, 36, [CX - 128, 182]),
       (8, CX + 110, 282, 40, 16, [CX + 140, 302]),
       (4, CX - 124, 58, 248, 16, [CX + 96, 64]) if f_ else None,
       (9, CX - 64, 248, 128, 34, [CX + 52, 264]) if f_ else None,
       (12, CX - 84, 202, 24, 26, [CX - 72, 224]) if f_ else None,
       (10, CX + 24, 260, 48, 48, [CX + 70, 304]) if not f_ else None,
       (11, CX - 54, 252, 12, 64, [CX - 48, 320]) if not f_ else None,
       (7, CX - 116, 196, 232, 20, [CX + 90, 206]) if not f_ else None)
    return v


both('cruise', cruise)


def yacht(face):
    front = face == 'front'
    v = View('yht' + ('F' if front else 'R'), face, 258)
    cx = CX
    # mast with spreaders and shrouds, sails seen edge-on
    v.add(f'<g stroke="#4A5A66" stroke-width="1.2"><line x1="{cx}" y1="14" x2="{cx-70}" y2="232"></line><line x1="{cx}" y1="14" x2="{cx+70}" y2="232"></line>'
          f'<line x1="{cx}" y1="80" x2="{cx-54}" y2="232"></line><line x1="{cx}" y1="80" x2="{cx+54}" y2="232"></line></g>'
          f'<line x1="{cx-26}" y1="80" x2="{cx+26}" y2="80" stroke="#4A5A66" stroke-width="2.4"></line><line x1="{cx-18}" y1="140" x2="{cx+18}" y2="140" stroke="#4A5A66" stroke-width="2.4"></line>')
    # mainsail pulled slightly to one side (sailing on port tack), genoa curve in front
    v.add(f'<path d="M{cx} 18 Q{cx+26} 120 {cx+22} 214 L{cx} 214 Z" fill="#F3F0E8" {S} stroke-width="1.2"></path>')
    v.add(f'<rect x="{cx-4}" y="10" width="8" height="216" fill="#C6BFAF" {S} stroke-width="1"></rect>')
    if front:
        v.add(f'<path d="M{cx} 24 Q{cx-44} 130 {cx-30} 228 L{cx} 230 Z" fill="#EDE6D6" {S} stroke-width="1.2"></path>')
    v.add(f'<path d="M{cx-2} 212 L{cx+30} 214 L{cx+30} 220 L{cx-2} 218 Z" fill="{N}"></path>')
    v.add(f'<path d="M{cx-40} 232 L{cx-34} 220 H{cx+34} L{cx+40} 232 Z" fill="#F3F0E8" {S} stroke-width="1.2"></path><rect x="{cx-26}" y="223" width="52" height="5" fill="#1C3A4F"></rect>')
    d = f'M{cx-74} 232 L{cx+74} 232 L{cx+70} 256 Q{cx+60} 276 {cx} 280 Q{cx-60} 276 {cx-70} 256 Z'
    v.hull_d = d + f' M{cx-10} 276 L{cx+10} 276 L{cx+8} 318 L{cx-8} 318 Z'
    v.add(f'<path d="M{cx-10} 276 L{cx+10} 276 L{cx+7} 314 L{cx-7} 314 Z" fill="#1C3A4F" {S} stroke-width="1.4"></path>'
          f'<ellipse cx="{cx}" cy="318" rx="16" ry="7" fill="#4A5A66" {S} stroke-width="1.4"></ellipse>')
    v.add(f'<path d="{d}" fill="#1C3A4F"></path><path d="{d}" fill="#7A2E1F" clip-path="url(#bw{v.k})"></path><path d="{d}" fill="none" {S} stroke-width="1.6"></path>')
    v.add(f'<path d="M{cx-74} 232 H{cx+74}" stroke="#C6BFAF" stroke-width="3"></path>')
    v.add(rail(cx - 70, cx + 70, 232, 10))
    if front:
        v.add(f'<path d="M{cx} 232 V280" stroke="{N}" stroke-width="1.6"></path>' + foam_bow(cx, 258, 74))
        v.add(f'<rect x="{cx-14}" y="236" width="28" height="10" rx="2" fill="#B7A88C" {S} stroke-width=".8"></rect>')
    else:
        v.add(f'<circle cx="{cx}" cy="226" r="11" fill="none" stroke="{N}" stroke-width="2.4"></circle><line x1="{cx}" y1="226" x2="{cx}" y2="232" stroke="{N}" stroke-width="2"></line>')
        v.add(rudder_end(cx, 272, 306, 8) + f'<text x="{cx}" y="250" text-anchor="middle" fill="#F3F0E8" font-family="Archivo, sans-serif" font-weight="800" font-size="10" letter-spacing="2">SEA BREEZE</text>')
        v.add(prop_end(cx + 22, 284, 8) + f'<path d="M{cx+22} 276 L{cx+16} 268" stroke="#3B4650" stroke-width="2.4"></path>')
        v.add(foam_stern(cx, 258, 74))
    v.add(v.sides())
    S_(v, (1, cx - 5, 30, 10, 180, [cx, 60]),
       (2, cx, 30, 26, 180, [cx + 20, 150]),
       (3, cx - 40, 30, 40, 196, [cx - 30, 190]) if front else None,
       (5, cx - 72, 30, 30, 200, [cx - 52, 120]),
       (6, cx - 40, 218, 80, 14, [cx + 50, 222]),
       (4, cx - 2, 210, 34, 12, [cx + 44, 206]),
       (8, cx - 16, 278, 32, 48, [cx - 26, 318]),
       (7, cx - 12, 214, 24, 18, [cx - 22, 206]) if not front else None,
       (9, cx - 5, 270, 10, 40, [cx, 300]) if not front else None,
       (11, cx + 12, 274, 20, 20, [cx + 34, 290]) if not front else None)
    return v


both('yacht', yacht)


def fastcat(face):
    front = face == 'front'
    v = View('ffc' + ('F' if front else 'R'), face, 246)
    cx = CX
    hulls = ''.join(f'M{cx+s*100-30} 214 H{cx+s*100+30} L{cx+s*100+25} 244 Q{cx+s*100+19} 260 {cx+s*100} 267 Q{cx+s*100-19} 260 {cx+s*100-25} 244 Z ' for s in (-1, 1))
    v.hull_d = hulls
    v.add(f'<path d="{hulls}" fill="#E9E4D6"></path><path d="{hulls}" fill="#2F5468" clip-path="url(#bw{v.k})"></path><path d="{hulls}" fill="none" {S} stroke-width="1.5"></path>')
    v.add(f'<path d="M{cx-134} 196 H{cx+134} V214 H{cx-134} Z" fill="#E9E4D6" {S} stroke-width="1.5"></path><path d="M{cx-70} 214 Q{cx} 204 {cx+70} 214" fill="#0B2233" fill-opacity=".25"></path>')
    v.add(f'<path d="M{cx-134} 204 H{cx+134}" stroke="#B8441A" stroke-width="4"></path>')
    v.add(f'<path d="M{cx-130} 196 V132 Q{cx-130} 120 {cx-118} 120 H{cx+118} Q{cx+130} 120 {cx+130} 132 V196 Z" fill="#F3F0E8" {S} stroke-width="1.5"></path>')
    v.add(f'<rect x="{cx-122}" y="140" width="244" height="22" fill="#1C3A4F"></rect>' + ''.join(f'<line x1="{x}" y1="140" x2="{x}" y2="162" stroke="#F3F0E8"></line>' for x in range(cx - 110, cx + 120, 22)))
    v.add(f'<path d="M{cx-70} 120 L{cx-60} 96 H{cx+60} L{cx+70} 120 Z" fill="#F3F0E8" {S} stroke-width="1.5"></path>')
    if front:
        v.add(f'<path d="M{cx-62} 100 H{cx+62} L{cx+66} 114 H{cx-66} Z" fill="#1C3A4F"></path>')
    v.add(f'<line x1="{cx}" y1="96" x2="{cx}" y2="62" stroke="{N}" stroke-width="2.4"></line>' + f'<rect x="{cx-17}" y="62" width="34" height="4" rx="2" fill="#F3F0E8" {S} stroke-width=".8"></rect>' + dome(cx + 30, 96, 7))
    v.add(''.join(f'<rect x="{cx+s*90-6}" y="106" width="12" height="14" rx="5" fill="#F3F0E8" {S} stroke-width=".8"></rect>' for s in (-1, 1)))
    if front:
        for s in (-1, 1):
            v.add(f'<path d="M{cx+s*100} 264 V276 M{cx+s*100-14} 278 H{cx+s*100+14}" stroke="#4A5A66" stroke-width="3" stroke-linecap="round"></path>')
        v.add(foam_bow(cx - 100, 246, 30) + foam_bow(cx + 100, 246, 30))
    else:
        for s in (-1, 1):
            v.add(f'<circle cx="{cx+s*100}" cy="238" r="12" fill="#8E9CA5" {S} stroke-width="1.2"></circle><circle cx="{cx+s*100}" cy="238" r="6" fill="#3B4650"></circle>'
                  f'<rect x="{cx+s*100-24}" y="256" width="48" height="4" fill="#4A5A66"></rect>')
        v.add(f'<rect x="{cx-127}" y="107" width="28" height="12" rx="2" fill="#E07B2A" {S} stroke-width=".9"></rect>')
        v.add(foam_stern(cx - 100, 246, 30) + foam_stern(cx + 100, 246, 30))
    v.add(v.sides())
    S_(v, (2, cx + 70, 210, 60, 56, [cx + 124, 240]),
       (5, cx - 122, 136, 244, 30, [cx - 60, 151]),
       (7, cx - 70, 94, 140, 26, [cx - 44, 107]),
       (8, cx - 18, 56, 36, 40, [cx - 22, 70]),
       (10, cx + 82, 104, 18, 18, [cx + 90, 96]),
       (11, cx - 116, 262, 32, 20, [cx - 100, 290]) if front else None,
       (1, cx - 116, 224, 32, 30, [cx - 100, 238]) if not front else None,
       (12, cx + 76, 252, 48, 10, [cx + 100, 270]) if not front else None,
       (9, cx - 129, 105, 32, 16, [cx - 144, 100]) if not front else None)
    return v


both('fastcat', fastcat)

# ============================================================ SERVICE & NAVY
def tug(face):
    front = face == 'front'

    def cargo(g):
        sg = g['sg']
        o = ''
        if not front:
            o += f'<rect x="{CX-34}" y="164" width="68" height="28" rx="4" fill="#8E9CA5" {S} stroke-width="1.2"></rect>' + winch_drums(CX, 178, 10, 20)
            o += f'<path d="M{CX-50} 150 V196 M{CX+50} 150 V196 M{CX-56} 150 H{CX+56}" stroke="#4A5A66" stroke-width="6"></path>'
            o += f'<path d="M{CX} 178 Q{CX+10} 220 {CX+4} 246" fill="none" stroke="#E2B13C" stroke-width="2.2"></path>'
        return o

    def extra(g):
        o = ''
        for s2 in (-1, 1):
            o += f'<path d="M{CX+s2*58} 108 L{CX+s2*64} 98 L{CX+s2*76} 96 L{CX+s2*76} 101 L{CX+s2*68} 108 Z" fill="#C2412B" {S} stroke-width=".8"></path>'
        o += ''.join(f'<rect x="{x}" y="200" width="10" height="30" rx="4" fill="#0B2233"></rect>' for x in (CX - 98, CX + 88))
        return o
    v, g = std('tug', face, wl=236, half=96, yd=196, yk=300, bilge=26, dr=20, aft=False, hw=104, tiers=2, th=24, whw=110, wing=100, whh=34,
               fun=None, cross=36, cargo=cargo, extra=extra, bulb=None, anch=None, name='', props=(), rudders=())
    v.add(''.join(nozzle_end(CX + s2 * 52, 300, 16) + prop_end(CX + s2 * 52, 300, 16) + f'<rect x="{CX+s2*52-5}" y="284" width="10" height="14" fill="{GREY}"></rect>' for s2 in (-1, 1)))
    v.add(f'<path d="M{CX-10} 300 L{CX+10} 300 L{CX+6} 322 L{CX-6} 322 Z" fill="#3B4650" {S} stroke-width="1"></path>')
    v.add(''.join(f'<rect x="{CX+s2*20-5}" y="108" width="10" height="20" fill="{GREY}" {S} stroke-width=".8"></rect>' for s2 in (-1, 1)))
    S_(v, (1, CX - 55, g['wtop'] - 10, 110, 44, [CX - 30, g['wtop'] + 10]),
       (6, CX - 78, 94, 22, 18, [CX - 84, 106]),
       (7, CX - 100, 198, 14, 34, [CX - 93, 216]),
       (8, CX + 34, 282, 36, 36, [CX + 76, 304]),
       (9, CX - 10, 298, 20, 24, [CX - 22, 316]),
       (11, CX + 14, 104, 14, 26, [CX + 20, 96]),
       (12, CX - 52, g['htop'], 104, 48, [CX + 30, g['htop'] + 24]) if front else None,
       (2, CX - 34, 164, 68, 28, [CX - 50, 176]) if not front else None,
       (5, CX - 56, 146, 112, 8, [CX + 66, 150]) if not front else None,
       (3, CX - 4, 196, 16, 50, [CX + 22, 220]) if not front else None,
       (4, CX - 96, 186, 40, 12, [CX - 70, 192]) if not front else None)
    return v


both('tug', tug)


def icebreaker(face):
    def extra(g):
        o = f'<path d="M{CX-112} 222 H{CX+112} V244 H{CX-112} Z" fill="#7A2E1F" fill-opacity=".0"></path>'
        o += f'<path d="M{CX-108} 220 H{CX+108}" stroke="#6E3424" stroke-width="10" clip-path="url(#hc{v_k[0]})"></path>'
        if g['front']:
            o += f'<path d="M{CX-60} 260 Q{CX} 300 {CX+60} 260" fill="none" stroke="#0B2233" stroke-opacity=".5"></path>'
            o += ''.join(f'<path d="M{x} 236 l12 -8 l10 6 l-8 8 Z" fill="#E6F1F5" {S} stroke-width=".7"></path>' for x in (CX - 170, CX - 140, CX + 120, CX + 150))
        else:
            o += f'<path d="M{CX-28} 176 Q{CX} 162 {CX+28} 176 V196 H{CX-28} Z" fill="#0B2233" fill-opacity=".5"></path>'
            o += ''.join(f'<path d="M{x} 236 l12 -6 l10 5 l-8 7 Z" fill="#E6F1F5" {S} stroke-width=".7"></path>' for x in (CX - 210, CX + 180))
        return o
    v_k = ['ibk' + ('F' if face == 'front' else 'R')]

    def cargo(g):
        if g['front']:
            return ''
        return crane_end(CX - 70, 176, 130, CX - 120, 110) + helideck_end(CX + 10, 122, 120)
    v, g = std('ibk', face, wl=232, half=112, yd=176, yk=300, bilge=36, dr=26, top='#B8441A', aft=False, hw=150, tiers=3, th=24, whw=170, wing=110, whh=26,
               fun=(54, 30, '#F3F0E8'), cross=40, cargo=cargo, extra=extra, bulb=None, anch=(194, 70), name='POLARIS', props=((-42, 270, 22), (42, 270, 22)),
               rudders=((-42, 246, 296, 9), (42, 246, 296, 9)), lb='davit')
    f_ = g['front']
    S_(v, (3, CX - 85, g['wtop'], 170, 26, [CX - 60, g['wtop'] + 13]),
       (4, CX - 27, g['wtop'] - 30, 54, 30, [CX + 32, g['wtop'] - 16]),
       (12, CX - 75, g['htop'], 150, 176 - g['htop'], [CX + 40, g['htop'] + 40]),
       (11, CX - 104, g['htop'] + 6, 28, 34, [CX - 91, g['htop'] + 46]),
       (2, CX - 112, 212, 224, 18, [CX + 96, 220]),
       (1, CX - 60, 230, 120, 70, [CX, 276]) if f_ else None,
       (7, CX - 30, 160, 60, 36, [CX, 186]) if not f_ else None,
       (5, CX - 50, 116, 120, 24, [CX + 50, 128]) if not f_ else None,
       (6, CX - 128, 104, 64, 72, [CX - 120, 140]) if not f_ else None,
       (9, CX + 18, 248, 48, 46, [CX + 66, 290]) if not f_ else None,
       (10, CX - 48, 244, 12, 52, [CX - 42, 306]) if not f_ else None)
    return v


both('icebreaker', icebreaker)


def dredger(face):
    def cargo(g):
        sg = -g['sg']
        o = (f'<rect x="{CX+sg*104-6}" y="150" width="12" height="46" fill="#E2B13C" {S} stroke-width="1"></rect><rect x="{CX+sg*104-14}" y="146" width="28" height="8" fill="#E2B13C" {S} stroke-width="1"></rect>'
             f'<path d="M{CX+sg*110} 156 L{CX+sg*124} 156 L{CX+sg*124} 300" fill="none" stroke="#4A5A66" stroke-width="8"></path>'
             f'<rect x="{CX+sg*124-12}" y="298" width="24" height="16" rx="3" fill="#4A5A66" {S} stroke-width="1"></rect>')
        if not g['front']:
            o += f'<rect x="{CX-80}" y="170" width="160" height="26" fill="#9C8C70" {S} stroke-width="1"></rect><path d="M{CX-80} 182 H{CX+80}" stroke="#7A6B52"></path>'
        else:
            o += f'<path d="M{CX-6} 196 V150 Q{CX-6} 140 {CX+4} 140 L{CX+20} 136" fill="none" stroke="#4A5A66" stroke-width="6"></path><path d="M{CX+20} 136 Q{CX+60} 112 {CX+90} 140" fill="none" stroke="#9C8C70" stroke-width="5" stroke-dasharray="6 4"></path>'
        return o
    v, g = std('drg', face, wl=226, half=110, yd=196, yk=300, bilge=16, top='#B8441A', aft=False, hw=120, tiers=3, th=24, whw=140, wing=100,
               fun=(40, 26, '#F3F0E8'), cross=36, cargo=cargo, bulb=None, thr=((244, 56),), anch=(206, 66), name='DREDGE KING',
               props=((-44, 266, 22), (44, 266, 22)), rudders=((-44, 236, 296, 9), (44, 236, 296, 9)))
    f_, sg = g['front'], -g['sg']
    S_(v, (10, CX - 70, g['wtop'], 140, 196 - g['wtop'], [CX - 40, g['wtop'] + 30]),
       (4, CX + sg * 104 - 14, 144, 28, 52, [CX + sg * 104, 140]),
       (2, CX + sg * 118, 150, 14, 150, [CX + sg * 138, 230]) if sg > 0 else (2, CX + sg * 132, 150, 14, 150, [CX + sg * 138, 230]),
       (3, CX + sg * 124 - 14, 296, 28, 20, [CX + sg * 146, 306]),
       (9, CX - 10, 130, 100, 66, [CX + 60, 150]) if f_ else None,
       (1, CX - 80, 168, 160, 28, [CX - 40, 182]) if not f_ else None,
       (12, CX + 20, 242, 48, 46, [CX + 64, 286]) if not f_ else None,
       (13, CX - 50, 236, 12, 60, [CX - 44, 306]) if not f_ else None)
    return v


both('dredger', dredger)


def cableship(face):
    def cargo(g):
        if g['front']:
            return ''
        return (f'<path d="M{CX-40} 196 L{CX-30} 110 H{CX+30} L{CX+40} 196" fill="none" stroke="#E2B13C" stroke-width="8"></path>'
                f'<circle cx="{CX}" cy="214" r="16" fill="#4A5A66" {S} stroke-width="1.2"></circle><circle cx="{CX}" cy="214" r="5" fill="#8E9CA5"></circle>'
                f'<path d="M{CX} 198 V178" stroke="{N}" stroke-width="2"></path><path d="M{CX+4} 228 Q{CX+10} 280 {CX+2} 330" fill="none" stroke="{N}" stroke-width="2.6"></path>'
                f'<rect x="{CX-50}" y="176" width="34" height="20" fill="#F3F0E8" {S} stroke-width="1"></rect><rect x="{CX+18}" y="180" width="30" height="16" fill="#6F7F89" {S} stroke-width="1"></rect>')

    def deck(g):
        if g['front']:
            return (f'<circle cx="{CX}" cy="204" r="14" fill="#4A5A66" {S} stroke-width="1.2"></circle><circle cx="{CX}" cy="204" r="5" fill="#8E9CA5"></circle>'
                    f'<path d="M{CX+4} 216 Q{CX+12} 270 {CX+2} 330" fill="none" stroke="{N}" stroke-width="2.4"></path>')
        return ''
    v, g = std('cbl', face, wl=230, half=104, yd=196, yk=306, bilge=16, top='#F3F0E8', aft=False, hw=130, tiers=4, th=22, whw=150, wing=110,
               fun=(40, 26, '#2F5468'), cross=40, cargo=cargo, deck=deck, bulb=None, thr=((246, 54),), anch=(212, 70), name='',
               props=((-44, 272, 22),), rudders=(), lb='davit')
    v.add(nozzle_end(CX + 44 * g['sg'] * (1 if g['front'] else -1), 300, 14) + prop_end(CX + 44 * g['sg'] * (1 if g['front'] else -1), 300, 14))
    v.add(dome(CX - 30, g['wtop'] - 4, 7) + dome(CX + 36, g['wtop'] - 4, 7))
    f_ = g['front']
    S_(v, (8, CX - 75, g['wtop'], 150, 196 - g['wtop'], [CX + 50, g['wtop'] + 40]),
       (9, CX - 40, g['wtop'] - 16, 86, 14, [CX - 30, g['wtop'] - 20]),
       (11, CX + 26, 284, 36, 32, [CX + 66, 306]) if f_ else (11, CX - 62, 284, 36, 32, [CX - 66, 306]),
       (7, CX - 16, 190, 32, 30, [CX + 26, 204]) if f_ else None,
       (10, CX - 54, 238, 108, 18, [CX - 44, 252]) if f_ else None,
       (2, CX - 4, 220, 20, 100, [CX + 20, 260]),
       (5, CX - 42, 106, 84, 90, [CX - 36, 120]) if not f_ else None,
       (4, CX - 18, 196, 36, 36, [CX - 24, 226]) if not f_ else None,
       (6, CX - 50, 174, 34, 22, [CX - 64, 186]) if not f_ else None,
       (3, CX + 16, 178, 34, 18, [CX + 56, 186]) if not f_ else None,
       (12, CX - 68, 250, 48, 46, [CX - 80, 280]) if not f_ else None)
    return v


both('cableship', cableship)


def frigate(face):
    def cargo(g):
        o = ''
        if g['front']:
            o += (f'<path d="M{CX-14} 184 H{CX+14} L{CX+10} 172 H{CX-10} Z" fill="#8E9CA5" {S} stroke-width="1"></path>'
                  f'<rect x="{CX-2}" y="150" width="4" height="24" fill="#6F7F89" {S} stroke-width=".6"></rect>'
                  f'<rect x="{CX-30}" y="160" width="60" height="16" fill="#6F7F89" {S} stroke-width=".8"></rect>'
                  + ''.join(f'<rect x="{x}" y="163" width="8" height="10" fill="#4A5A66"></rect>' for x in range(CX - 26, CX + 26, 10)))
        else:
            o += f'<rect x="{CX-50}" y="130" width="100" height="56" fill="#A9B5BD" {S} stroke-width="1.4"></rect><path d="M{CX-46} 134 H{CX+46} V182 H{CX-46} Z" fill="#6F7F89"></path>'
            o += ''.join(f'<line x1="{CX-46}" y1="{y}" x2="{CX+46}" y2="{y}" stroke="#4A5A66"></line>' for y in range(142, 182, 10))
            o += helideck_end(CX, 186, 180).replace('fill="#4A5A66"', 'fill="#8E9CA5"', 1)
        return o
    v, g = std('frg', face, wl=236, half=74, yd=196, yk=296, bilge=30, dr=24, flare=10, top='#8E9CA5', bottom='#5A2A22', aft=True,
               hw=96, tiers=2, th=24, hb=148, whw=110, wing=70, whh=24, fun=(40, 24, '#6F7F89'), cross=None, cargo=cargo,
               bulb=None, hc='#A9B5BD', anch=(208, 44), name='F 802', props=((-30, 276, 18), (30, 276, 18)), rudders=((-30, 252, 300, 8), (30, 252, 300, 8)))
    v.add(f'<path d="M{CX-56} 148 L{CX-50} 196 H{CX+50} L{CX+56} 148 Z" fill="#A9B5BD" {S} stroke-width="1.2"></path>')
    v.add(f'<path d="M{CX-12} {g["wtop"]} L{CX-6} 30 H{CX+6} L{CX+12} {g["wtop"]} Z" fill="#A9B5BD" {S} stroke-width="1"></path><rect x="{CX-22}" y="40" width="44" height="12" fill="#6F7F89" {S} stroke-width=".8"></rect><circle cx="{CX}" cy="24" r="11" fill="#F3F0E8" {S} stroke-width="1"></circle>')
    v.add(f'<rect x="{CX+34*g["sg"]-7}" y="{g["wtop"]-14}" width="14" height="14" rx="3" fill="#F3F0E8" {S} stroke-width=".9"></rect><rect x="{CX+34*g["sg"]-3}" y="{g["wtop"]-6}" width="6" height="6" fill="#4A5A66"></rect>')
    if g['front']:
        v.add(f'<ellipse cx="{CX}" cy="290" rx="16" ry="14" fill="#4A5A66" {S} stroke-width="1.2"></ellipse>')
    f_, sg = g['front'], g['sg']
    S_(v, (3, CX - 55, g['wtop'], 110, 24, [CX - 40, g['wtop'] + 12]),
       (4, CX - 22, 12, 44, g['wtop'] - 12, [CX + 30, 46]),
       (5, CX - 20, g['wtop'] - 28, 40, 28, [CX - 34, g['wtop'] - 14]),
       (8, CX + 34 * sg - 8, g['wtop'] - 16, 16, 16, [CX + 54 * sg, g['wtop'] - 10]),
       (1, CX - 16, 148, 32, 38, [CX + 24, 150]) if f_ else None,
       (2, CX - 30, 158, 60, 20, [CX - 40, 168]) if f_ else None,
       (10, CX - 18, 274, 36, 32, [CX, 290]) if f_ else None,
       (6, CX - 50, 128, 100, 58, [CX + 30, 150]) if not f_ else None,
       (7, CX - 90, 182, 180, 22, [CX - 70, 196]) if not f_ else None,
       (11, CX + 10, 256, 40, 40, [CX + 52, 290]) if not f_ else None,
       (12, CX - 36, 252, 12, 48, [CX - 30, 310]) if not f_ else None)
    return v


both('frigate', frigate)


def submarine(face):
    front = face == 'front'
    v = View('sub' + ('F' if front else 'R'), face, 110)
    cx, cy, r = CX, 220, 60
    d = f'M{cx-r} {cy} A{r} {r} 0 1 1 {cx+r} {cy} A{r} {r} 0 1 1 {cx-r} {cy} Z'
    v.hull_d = d + f' M{cx-12} 160 V70 Q{cx} 62 {cx+12} 70 V160 Z'
    v.add(f'<path d="M{cx-12} 162 V72 Q{cx} 62 {cx+12} 72 V162 Z" fill="#1E2B33" {S} stroke-width="1.4"></path>')
    v.add(f'<rect x="{cx-3}" y="34" width="6" height="40" fill="#4A5A66" {S} stroke-width=".8"></rect><rect x="{cx-5}" y="30" width="10" height="6" fill="#4A5A66"></rect>')
    v.add(f'<rect x="{cx+6}" y="48" width="5" height="26" fill="#4A5A66" {S} stroke-width=".8"></rect>')
    v.add(f'<path d="M{cx-12} 112 H{cx-64} L{cx-60} 120 H{cx-12} Z M{cx+12} 112 H{cx+64} L{cx+60} 120 H{cx+12} Z" fill="#1E2B33" {S} stroke-width="1.2"></path>')
    v.add(f'<path d="{d}" fill="#1E2B33" {S} stroke-width="1.6"></path><path d="M{cx-r+8} {cy-20} A{r-8} {r-8} 0 0 1 {cx-8} {cy-r+8}" fill="none" stroke="#FFFFFF" stroke-opacity=".15" stroke-width="6"></path>')
    if front:
        v.add(''.join(f'<circle cx="{cx+x}" cy="{cy+y}" r="7" fill="#0B1116" stroke="#4A5A66"></circle>' for x, y in ((-20, -12), (20, -12), (-20, 12), (20, 12))))
        v.add(f'<circle cx="{cx}" cy="{cy}" r="34" fill="none" stroke="#4A5A66" stroke-dasharray="4 3"></circle>')
    else:
        v.add(f'<path d="M{cx-90} {cy-2} H{cx+90} V{cy+2} H{cx-90} Z M{cx-2} {cy-80} H{cx+2} V{cy+80} H{cx-2} Z" fill="#2A3A44" {S} stroke-width="1"></path>')
        v.add(prop_end(cx, cy, 30, blades=7))
    v.add(v.sides())
    S_(v, (1, cx - 12, 64, 24, 98, [cx - 24, 140]),
       (2, cx - 5, 28, 10, 46, [cx - 18, 40]),
       (3, cx + 5, 46, 8, 28, [cx + 22, 52]),
       (4, cx - 64, 108, 128, 14, [cx + 64, 104]),
       (8, cx - 36, cy - 36, 72, 72, [cx, cy]) if front else None,
       (5, cx - 90, cy - 80, 180, 160, [cx + 80, cy - 12]) if not front else None,
       (6, cx - 30, cy - 30, 60, 60, [cx, cy]) if not front else None)
    return v


both('submarine', submarine)


def cutterdredger(face):
    front = face == 'front'

    def cargo(g):
        if front:
            return (f'<path d="M{CX-40} 196 L{CX} 96 L{CX+40} 196" fill="none" stroke="#E2B13C" stroke-width="7"></path>'
                    f'<line x1="{CX}" y1="96" x2="{CX}" y2="240" stroke="#4A5A66" stroke-width="2"></line><path d="M{CX-9} 252 L{CX-7} 284 H{CX+7} L{CX+9} 252 Z" fill="#E2B13C" stroke="#0B2233" stroke-width="1.2"></path>'
                    f'<rect x="{CX-24}" y="236" width="48" height="16" fill="#4A5A66" {S} stroke-width="1.2"></rect>'
                    f'<circle cx="{CX}" cy="300" r="22" fill="#C9A34E" {S} stroke-width="1.5"></circle>'
                    + ''.join(f'<path d="M{CX} 300 L{CX+20*c} {300+20*s_}" stroke="#7A5E22" stroke-width="2"></path>' for c, s_ in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))))
        return (''.join(f'<rect x="{x-6}" y="{y}" width="12" height="{330-y}" fill="#4A5A66" {S} stroke-width="1"></rect>' for x, y in ((CX - 40, 56),)) + f'<rect x="{CX+34}" y="24" width="12" height="230" fill="#4A5A66" {S} stroke-width="1"></rect>'
                + ''.join(f'<ellipse cx="{x}" cy="224" rx="12" ry="6" fill="#E07B2A" {S} stroke-width=".8"></ellipse>' for x in (CX - 220, CX - 190, CX - 160, CX - 130))
                + f'<path d="M{CX-240} 220 H{CX-120}" stroke="#4A5A66" stroke-width="5"></path>')
    v, g = std('csd', face, wl=226, half=120, yd=196, yk=260, bilge=6, top='#E2B13C', aft=True, hw=150, tiers=2, th=26, whw=120, wing=70, whh=30,
               fun=None, cross=36, extra=cargo, bulb=None, anch=None, name='', props=(), rudders=(), foam=False)
    v.add(f'<path d="M{CX-118} 238 H{CX+118}" stroke="#0B2233" stroke-opacity=".3" stroke-width="1"></path>')
    if front:
        v.add(f'<path d="M{CX-80} 340 Q{CX} 318 {CX+80} 340 Z" fill="#9C8C70"></path>')
    S_(v, (12, CX - 75, g['htop'], 150, 52, [CX + 60, g['htop'] + 26]),
       (11, CX - 60, g['wtop'], 120, 30, [CX - 40, g['wtop'] + 14]),
       (1, CX - 24, 278, 48, 44, [CX + 30, 300]) if front else None,
       (3, CX - 42, 92, 84, 104, [CX - 30, 150]) if front else None,
       (4, CX - 24, 232, 48, 22, [CX + 36, 244]) if front else None,
       (5, CX - 46, 56, 12, 274, [CX - 60, 76]) if not front else None,
       (6, CX + 34, 24, 12, 230, [CX + 56, 60]) if not front else None,
       (10, CX - 240, 212, 180, 20, [CX - 200, 206]) if not front else None)
    return v


both('cutterdredger', cutterdredger)


def carrier(face):
    front = face == 'front'

    def cargo(g):
        L_, R_ = (CX - 150, CX + 190) if front else (CX - 190, CX + 150)
        o = (f'<path d="M{L_} 96 H{R_} L{R_} 108 H{L_} Z" fill="#4A5A66" {S} stroke-width="1.4"></path>'
             f'<path d="M{CX-120} 108 L{CX-90} 196 M{CX+120} 108 L{CX+90} 196" stroke="#6F7F89" stroke-width="10"></path>')
        isl = CX - 110 * (1 if front else -1)
        o += (f'<rect x="{isl-22}" y="44" width="44" height="52" fill="#A9B5BD" {S} stroke-width="1.4"></rect><rect x="{isl-18}" y="50" width="36" height="8" fill="#0B2233"></rect>'
              f'<path d="M{isl-6} 44 L{isl-4} 14 H{isl+4} L{isl+6} 44 Z" fill="#8E9CA5" {S} stroke-width="1"></path><circle cx="{isl}" cy="14" r="8" fill="#F3F0E8" {S} stroke-width="1"></circle>')
        o += ''.join(f'<path d="M{x-14} 96 L{x} 84 L{x+14} 96 Z M{x-24} 92 H{x+24}" fill="#8E9CA5" stroke="#0B2233" stroke-width="1.2"></path>' for x in (CX - 120, CX - 40))
        el = CX - 150 * (1 if front else -1)
        o += f'<rect x="{el-24}" y="114" width="48" height="6" fill="#0B2233"></rect><path d="M{el-24} 120 V140 M{el+24} 120 V140" stroke="#4A5A66" stroke-width="2"></path>'
        o += f'<rect x="{CX+(1 if front else -1)*172-8}" y="108" width="16" height="14" rx="4" fill="#F3F0E8" {S} stroke-width=".9"></rect>'
        return o
    v, g = std('cvn', face, wl=240, half=96, yd=196, yk=300, bilge=20, top='#8E9CA5', bottom='#5A2A22', house_on=False, cargo=cargo,
               bulb=(286, 22), anch=(210, 56), name='', props=((-60, 278, 20), (-24, 284, 20), (24, 284, 20), (60, 278, 20)),
               rudders=((-42, 250, 296, 9), (42, 250, 296, 9)))
    v.add(f'<path d="M{CX-96} 196 L{CX-110} 108 H{CX+110} L{CX+96} 196 Z" fill="#8E9CA5" {S} stroke-width="1.4"></path>'
          f'<rect x="{CX-80}" y="120" width="160" height="50" fill="#5E6E79" {S} stroke-width="1"></rect>'
          f'<path d="M{CX-80} 120 H{CX+80}" stroke="#0B2233" stroke-width="2"></path>')
    isl = CX - 110 * (1 if front else -1)
    el = CX - 150 * (1 if front else -1)
    S_(v, (1, CX - (150 if front else 190), 92, 340, 16, [CX - 70, 100]),
       (5, isl - 22, 44, 44, 52, [isl, 74]),
       (6, isl - 10, 4, 20, 40, [isl + 22, 18]),
       (7, el - 24, 110, 48, 32, [el, 132]),
       (8, CX - 80, 120, 160, 50, [CX + 40, 146]),
       (10, CX + (1 if front else -1) * 172 - 9, 106, 18, 18, [CX + (1 if front else -1) * 172, 134]),
       (12, CX + 4, 262, 76, 42, [CX + 84, 296]) if not front else None,
       (13, CX - 48, 250, 12, 46, [CX - 42, 312]) if not front else None)
    return v


both('carrier', carrier)


def research(face):
    front = face == 'front'

    def cargo(g):
        if front:
            return ''
        return (f'<path d="M{CX-70} 176 L{CX-56} 60 H{CX+56} L{CX+70} 176" fill="none" stroke="#E07B2A" stroke-width="9"></path>'
                f'<circle cx="{CX}" cy="66" r="7" fill="#4A5A66" {S} stroke-width="1"></circle><line x1="{CX}" y1="72" x2="{CX}" y2="250" stroke="{N}" stroke-width="1"></line>'
                f'<path d="M{CX-14} 250 h28 l6 6 l-6 6 h-28 Z" fill="#E2B13C" {S} stroke-width="1"></path>')

    def extra(g):
        s2 = -1 if front else 1
        x = CX + s2 * 108
        return (f'<path d="M{CX+s2*80} 176 V110 H{x+s2*30}" fill="none" stroke="#E07B2A" stroke-width="6"></path><line x1="{x+s2*30}" y1="112" x2="{x+s2*30}" y2="282" stroke="{N}" stroke-width="1"></line>'
                f'<rect x="{x+s2*30-12}" y="282" width="24" height="28" rx="3" fill="none" stroke="#4A5A66" stroke-width="2"></rect>'
                + ''.join(f'<rect x="{x+s2*30-9+i*6}" y="285" width="4" height="18" rx="2" fill="#8E9CA5"></rect>' for i in range(4))
                + f'<rect x="{CX-12}" y="290" width="24" height="26" fill="#4A5A66" {S} stroke-width="1.2"></rect>')
    v, g = std('rsv', face, wl=236, half=96, yd=176, yk=290, bilge=18, top='#F3F0E8', bottom='#1C3A4F', aft=False, hw=120, tiers=3, th=22,
               whw=140, wing=84, whh=28, fun=None, cross=40, cargo=cargo, extra=extra, bulb=None, thr=((236, 50),), anch=(192, 60),
               props=((0, 262, 24),), rudders=((0, 234, 290, 10),))
    v.add(f'<path d="M{CX-96} 190 H{CX+96}" stroke="#1C3A4F" stroke-width="4" clip-path="url(#hc{v.k})"></path>')
    v.add(dome(CX - 40, g['wtop'] - 4, 8))
    sx = CX + (-1 if front else 1) * 138
    S_(v, (15, CX - 70, g['wtop'], 140, 28, [CX - 44, g['wtop'] + 14]),
       (16, CX - 40, g['wtop'] - 36, 80, 32, [CX + 30, g['wtop'] - 30]),
       (14, CX - 60, g['htop'], 120, 176 - g['htop'], [CX + 40, g['htop'] + 30]),
       (5, min(CX + (-1 if front else 1) * 80, sx) - 4, 104, abs(sx - CX) - 70, 72, [sx, 118]),
       (6, sx - 14, 280, 28, 32, [sx + (-1 if front else 1) * 26, 296]),
       (11, CX - 14, 288, 28, 30, [CX, 304]),
       (17, CX - 50, 226, 100, 20, [CX + 40, 236]) if front else None,
       (3, CX - 72, 56, 144, 120, [CX - 64, 80]) if not front else None,
       (4, CX - 16, 244, 34, 20, [CX + 30, 256]) if not front else None,
       (2, CX - 26, 238, 52, 50, [CX + 28, 282]) if not front else None)
    return v


both('research', research)

# ===================================================================== OFFSHORE
def jackup(face):
    front = face == 'front'
    v = View('jku' + ('F' if front else 'R'), face, 250)
    legs = (CX - 150, CX + 150, CX) if front else (CX - 150, CX + 150)
    v.hull_d = ' '.join(f'M{x-18} 250 h36 v80 h-36 Z' for x in legs)
    v.add(f'<path d="M0 322 Q200 314 420 320 T1000 318 L1000 340 L0 340 Z" fill="#B7A88C"></path>')
    for x in legs:
        v.add(f'<g opacity="{.6 if (front and x == CX) else 1}">' + lattice_end(x - 17, x + 17, 30, 318) + f'<path d="M{x-28} 318 H{x+28} L{x+18} 330 H{x-18} Z" fill="#4A5A66"></path></g>')
    v.add(f'<rect x="{CX-180}" y="170" width="360" height="40" fill="#D9D2C3" {S} stroke-width="2"></rect><rect x="{CX-180}" y="192" width="360" height="18" fill="#8E9CA5"></rect>')
    for x in (CX - 150, CX + 150):
        v.add(f'<rect x="{x-26}" y="140" width="52" height="76" fill="#8E9CA5" {S} stroke-width="1.5"></rect><path d="M{x-26} 140 L{x+26} 216 M{x+26} 140 L{x-26} 216" stroke="#4A5A66" stroke-width="1.2"></path>')
    if front:
        v.add(derrick_end(CX, 132, 34, 64, 22))
        v.add(f'<rect x="{CX-100}" y="96" width="200" height="74" fill="#F3F0E8" {S} stroke-width="1.5"></rect>'
              + ''.join(f'<rect x="{x}" y="{y}" width="12" height="8" fill="#1C3A4F"></rect>' for y in (108, 126, 144) for x in range(CX - 90, CX + 90, 22)))
        v.add(helideck_end(CX, 88, 220))
        v.add(lifeboat_end(CX - 116, 150, 24, davit=-1) + lifeboat_end(CX + 116, 150, 24, davit=1))
    else:
        v.add(f'<rect x="{CX-60}" y="146" width="120" height="24" fill="#E2B13C" {S} stroke-width="2"></rect>')
        v.add(derrick_end(CX, 136, 34, 64, 22) + f'<rect x="{CX-60}" y="132" width="120" height="10" fill="#B8441A" {S} stroke-width="1.5"></rect>')
        v.add(f'<line x1="{CX}" y1="170" x2="{CX}" y2="320" stroke="#4A5A66" stroke-width="4"></line>')
        v.add(crane_end(CX + 110, 170, 120, CX + 60, 70))
    v.add(v.sides())
    S_(v, (7, CX - 167, 220, 34, 98, [CX - 150, 290]),
       (6, CX + 124, 140, 52, 76, [CX + 150, 176]),
       (11, CX - 124, 170, 248, 40, [CX - 60, 200]),
       (1, CX - 32, 34, 64, 98, [CX - 22, 60]),
       (9, CX - 100, 96, 200, 74, [CX + 70, 136]) if front else None,
       (10, CX - 110, 80, 220, 20, [CX + 96, 82]) if front else None,
       (12, CX - 60, 146, 120, 24, [CX + 72, 158]) if not front else None,
       (5, CX - 60, 130, 120, 12, [CX - 70, 134]) if not front else None,
       (8, CX + 50, 60, 72, 110, [CX + 80, 100]) if not front else None)
    return v


both('jackup', jackup)


def semisub(face):
    front = face == 'front'
    v = View('smi' + ('F' if front else 'R'), face, 228)
    cols = (CX - 130, CX + 130)
    v.hull_d = ' '.join(f'M{x-30} 200 h60 v80 h-60 Z' for x in cols) + f' M{CX-170} 270 h340 v40 h-340 Z'
    for x in cols:
        v.add(f'<rect x="{x-40}" y="270" width="80" height="40" rx="14" fill="#E2B13C" {S} stroke-width="2"></rect>')
        v.add(f'<rect x="{x-30}" y="140" width="60" height="134" rx="8" fill="#E2B13C" {S} stroke-width="2"></rect>')
        v.add(f'<rect x="{x-36}" y="212" width="72" height="30" rx="8" fill="#D49A2A" {S} stroke-width="1.6"></rect>')
    v.add(f'<rect x="{CX-100}" y="250" width="200" height="12" fill="#C9A34E" {S} stroke-width="1.6"></rect>')
    v.add(f'<path d="M{CX-100} 160 L{CX-40} 250 M{CX+100} 160 L{CX+40} 250" stroke="#C9A34E" stroke-width="9"></path><path d="M{CX-100} 160 L{CX-40} 250 M{CX+100} 160 L{CX+40} 250" stroke="#0B2233" stroke-width="1" stroke-opacity=".4"></path>')
    v.add(f'<rect x="{CX-170}" y="106" width="340" height="40" fill="#8E9CA5" {S} stroke-width="2"></rect><rect x="{CX-170}" y="106" width="340" height="9" fill="#C6BFAF"></rect>')
    house = f'<rect x="{CX-84}" y="70" width="168" height="36" fill="#F3F0E8" {S} stroke-width="1.5"></rect>' + ''.join(f'<rect x="{x}" y="78" width="12" height="8" fill="#1C3A4F"></rect>' for x in range(CX - 76, CX + 76, 20))
    v.add(derrick_end(CX, 106, 10, 70, 22) + house if front else house + derrick_end(CX, 106, 10, 70, 22))
    v.add(f'<rect x="{CX-182}" y="146" width="18" height="40" fill="#4A5A66" {S} stroke-width="1"></rect><rect x="{CX+164}" y="146" width="18" height="40" fill="#4A5A66" {S} stroke-width="1"></rect>')
    v.add(''.join(f'<rect x="{x-10}" y="96" width="20" height="10" fill="#4A5A66" {S} stroke-width=".8"></rect><circle cx="{x}" cy="96" r="6" fill="#8E9CA5" {S} stroke-width=".8"></circle>' for x in (CX - 154, CX + 154)))
    sg = 1 if front else -1
    v.add(crane_end(CX - 110, 106, 70, CX - 170, 30))   # from ahead the forward crane (starboard), from astern the after one (port)
    v.add(lifeboat_end(CX + 124, 82, 24, davit=0) + rib_end(CX + 98 * sg if front else CX - 66, 88, 22))
    v.add(v.sides())
    S_(v, (1, CX - 35, 10, 70, 96, [CX + 16, 46]),
       (2, CX - 170, 106, 340, 40, [CX + 60, 120]),
       (3, CX + 100, 140, 60, 72, [CX + 130, 176]),
       (4, CX - 166, 212, 72, 30, [CX - 130, 228]),
       (5, CX - 100, 248, 200, 16, [CX, 256]),
       (6, CX - 104, 156, 70, 96, [CX - 72, 206]),
       (7, CX - 184, 146, 22, 40, [CX - 196, 170]),
       (8, CX + 144, 88, 22, 18, [CX + 176, 92]),
       (9, CX + 110, 78, 28, 26, [CX + 126, 66]),
       (10, (CX + 98 if front else CX - 66) - 12, 84, 24, 18, [CX + 92, 74] if front else [CX - 66, 72]),
       (11, CX - 176, 26, 72, 80, [CX - 170, 46]),
       (12, CX + 90, 270, 80, 40, [CX + 130, 290]))
    return v


both('semisub', semisub)


def cranevessel(face):
    front = face == 'front'
    v = View('scv' + ('F' if front else 'R'), face, 226)
    cols = (CX - 140, CX + 140)
    v.hull_d = ' '.join(f'M{x-34} 190 h68 v90 h-68 Z' for x in cols) + f' M{CX-184} 270 h368 v40 h-368 Z'
    for x in cols:
        v.add(f'<rect x="{x-44}" y="270" width="88" height="40" rx="16" fill="#B8441A" {S} stroke-width="2"></rect>')
        v.add(f'<rect x="{x-34}" y="170" width="68" height="104" rx="10" fill="#B8441A" {S} stroke-width="2"></rect>')
    v.add(f'<rect x="{CX-180}" y="130" width="360" height="44" fill="#F3F0E8" {S} stroke-width="2"></rect><rect x="{CX-180}" y="158" width="360" height="16" fill="#B8441A"></rect>')
    sg = 1 if front else -1
    for s2, lbl in ((-sg, '4000t'), (sg, '3000t')):   # the large crane stands on the starboard side
        x = CX + s2 * 120
        v.add(f'<rect x="{x-44}" y="84" width="88" height="46" fill="#F3F0E8" {S} stroke-width="2"></rect><text x="{x}" y="113" text-anchor="middle" fill="#B8441A" font-family="Archivo, sans-serif" font-weight="800" font-size="13">{lbl}</text>')
        v.add(f'<path d="M{x-30} 84 L{x} 54 L{x+30} 84" fill="none" stroke="{N}" stroke-width="3"></path>')
        v.add(f'<line x1="{x}" y1="80" x2="{x+s2*60}" y2="8" stroke="{N}" stroke-width="7"></line><line x1="{x}" y1="80" x2="{x+s2*60}" y2="8" stroke="#B8441A" stroke-width="3"></line>')
    if front:
        v.add(f'<rect x="{CX-44}" y="96" width="88" height="34" fill="#F3F0E8" {S} stroke-width="1.5"></rect>' + ''.join(f'<rect x="{x}" y="104" width="10" height="7" fill="#1C3A4F"></rect>' for x in range(CX - 36, CX + 36, 16)) + helideck_end(CX, 88, 100))
    else:
        v.add(derrick_end(CX, 130, 10, 40, 22))
    v.add(v.sides())
    S_(v, (2, CX + 120 * sg - 44, 84, 88, 46, [CX + 150 * sg, 100]),
       (3, CX - 120 * sg - 44, 84, 88, 46, [CX - 150 * sg, 100]),
       (4, CX - 120 * sg - 30, 50, 60, 34, [CX - 120 * sg, 64]),
       (5, CX - 150 * sg - 32, 4, 64, 76, [CX - 172 * sg, 34]),
       (8, CX - 50, 84, 100, 46, [CX, 114]) if front else None,
       (1, CX - 24, 10, 48, 120, [CX + 20, 50]) if not front else None)
    return v


both('cranevessel', cranevessel)


# what the drill ship and the pipelay vessel show: the lower half of the thrusters under the hull, the engine casing at the stern, the reels
THRUSTERS = '<path d="M426 301 A24 24 0 0 0 474 301 M526 301 A24 24 0 0 0 574 301" stroke="#0B2233" stroke-width="9" fill="none"></path><path d="M426 301 A24 24 0 0 0 474 301 M526 301 A24 24 0 0 0 574 301" stroke="#6F7F89" stroke-width="6" fill="none"></path>'
CASING = '<g><rect x="455" y="160" width="90" height="36" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect><rect x="463" y="170" width="9" height="8" fill="#1C3A4F"></rect><rect x="480" y="170" width="9" height="8" fill="#1C3A4F"></rect><rect x="511" y="170" width="9" height="8" fill="#1C3A4F"></rect><rect x="528" y="170" width="9" height="8" fill="#1C3A4F"></rect><rect x="485" y="130" width="30" height="30" fill="#0B2233"></rect><rect x="485" y="138" width="30" height="8" fill="#B8432C"></rect><path d="M493 130 v-7 M501 130 v-9 M508 130 v-6" stroke="#4A5A66" stroke-width="3"></path></g>'
REELS = '<rect x="396" y="110" width="78" height="82" fill="#C9A34E" stroke="#0B2233" stroke-width="1.4"></rect><path d="M405 111 v80 M413 111 v80 M421 111 v80 M429 111 v80 M437 111 v80 M445 111 v80 M453 111 v80 M461 111 v80 M469 111 v80" stroke="#7A5E22" stroke-width="1.8"></path><rect x="391" y="104" width="7" height="90" rx="2" fill="#4A5A66" stroke="#0B2233" stroke-width="1.2"></rect><rect x="472" y="104" width="7" height="90" rx="2" fill="#4A5A66" stroke="#0B2233" stroke-width="1.2"></rect><rect x="526" y="110" width="78" height="82" fill="#C9A34E" stroke="#0B2233" stroke-width="1.4"></rect><path d="M535 111 v80 M543 111 v80 M551 111 v80 M559 111 v80 M567 111 v80 M575 111 v80 M583 111 v80 M591 111 v80 M599 111 v80" stroke="#7A5E22" stroke-width="1.8"></path><rect x="521" y="104" width="7" height="90" rx="2" fill="#4A5A66" stroke="#0B2233" stroke-width="1.2"></rect><rect x="602" y="104" width="7" height="90" rx="2" fill="#4A5A66" stroke="#0B2233" stroke-width="1.2"></rect>'


def drillship(face):
    front = face == 'front'

    def cargo(g):
        o = derrick_end(CX, 150, 20, 80, 26) + f'<rect x="{CX-60}" y="146" width="120" height="10" fill="#B8441A" {S} stroke-width="1.5"></rect>'
        o += f'<rect x="{CX-50}" y="156" width="100" height="40" fill="#D9D2C3" {S} stroke-width="1.4"></rect>'
        o += crane_end(CX + 90 * g['sg'], 196, 140, CX + 140 * g['sg'], 110)
        o += ''.join(f'<rect x="{CX-100+i*7}" y="180" width="6" height="16" rx="3" fill="#8E9CA5" {S} stroke-width=".5"></rect>' for i in range(6))
        return o
    v, g = std('drl', face, wl=232, half=110, yd=196, yk=300, bilge=16, top='#1C3A4F', aft=not front, hw=180, tiers=4, th=22, whw=150, wing=110,
               fun=None, cross=36, cargo=cargo, bulb=None, thr=((250, 56),), anch=(210, 70), name='DEEP DRILLER',
               props=((-50, 274, 20), (50, 274, 20)), rudders=(), lb='davit')
    v.add(THRUSTERS if front else CASING + ''.join(nozzle_end(CX + s2 * 50, 274, 20) + f'<rect x="{CX+s2*50-5}" y="250" width="10" height="4" fill="{GREY}"></rect>' for s2 in (-1, 1)))
    if front:
        v.add(helideck_end(CX, g['wtop'] - 10, 170))
    S_(v, (1, CX - 40, 16, 80, 134, [CX - 26, 40]),
       (2, CX - 60, 144, 120, 14, [CX + 70, 150]) if not front else None,
       (3, CX - 104, 176, 46, 20, [CX - 84, 172]) if not front else None,
       (4, CX + 90 * g['sg'] - (0 if g['sg'] > 0 else 60), 100, 60, 96, [CX + 140 * g['sg'], 150]),
       (5, CX - 90, g['wtop'] - 14, 180, 196 - g['wtop'] + 14, [CX + 60, g['htop'] + 30]) if front else None)
    return v


both('drillship', drillship)


def fpso(face):
    front = face == 'front'

    def cargo(g):
        o = ''
        if front:
            o += f'<rect x="{CX-30}" y="166" width="60" height="30" fill="#8E9CA5" {S} stroke-width="1.2"></rect><path d="M{CX-30} 166 L{CX} 150 L{CX+30} 166" fill="#6F7F89" {S} stroke-width="1"></path>'
            o += ''.join(f'<path d="M{CX+x} 196 Q{CX+x*1.4} 270 {CX+x*3} 330" fill="none" stroke="#E2B13C" stroke-width="2"></path>' for x in (-14, -6, 6, 14))
        o += ''.join(f'<rect x="{CX-110+i*56}" y="{140 - (i % 2) * 16}" width="50" height="{56 + (i % 2) * 16}" fill="{c}" {S} stroke-width="1.2"></rect>' for i, c in enumerate(('#D9D2C3', '#C6BFAF', '#D9D2C3', '#C6BFAF')))
        o += f'<line x1="{CX+80*g["sg"]}" y1="130" x2="{CX+130*g["sg"]}" y2="20" stroke="{N}" stroke-width="4"></line><path d="M{CX+130*g["sg"]-6} 20 Q{CX+130*g["sg"]} 4 {CX+130*g["sg"]+6} 20 Z" fill="#E07B2A"></path>'
        return o
    v, g = std('fps', face, wl=222, half=118, yd=196, yk=300, bilge=10, top='#1C3A4F', aft=front, hw=140, tiers=4, th=22, whw=140, wing=80,
               fun=None, cross=36, cargo=cargo, bulb=None, thr=(), anch=None, name='', props=(), rudders=(), lb='davit')
    if not front:
        v.add(f'<path d="M{CX+20} 196 Q{CX+60} 240 {CX+120} 300" fill="none" stroke="#2F2F2F" stroke-width="4"></path>')
    S_(v, (3, CX - 110, 120, 220, 76, [CX - 50, 160]),
       (2, CX + 80 * g['sg'] - (0 if g['sg'] > 0 else 50), 14, 56, 116, [CX + 130 * g['sg'], 40]),
       (1, CX - 34, 148, 68, 180, [CX - 40, 230]) if front else None,
       (4, CX - 70, g['wtop'], 140, 196 - g['wtop'], [CX + 70, g['htop'] + 20]) if front else (4, CX - 70, g['wtop'], 140, 30, [CX + 60, g['wtop'] + 12]),
       (5, CX + 20, 196, 100, 104, [CX + 80, 254]) if not front else None)
    return v


both('fpso', fpso)


def pipelay(face):
    front = face == 'front'

    def cargo(g):
        o = ''
        if not front:
            o += f'<path d="M{CX-30} 196 L{CX-20} 20 H{CX+20} L{CX+30} 196" fill="none" stroke="#E2B13C" stroke-width="8"></path><line x1="{CX}" y1="20" x2="{CX}" y2="320" stroke="#4A5A66" stroke-width="4"></line>'
        o += REELS   # the reels stand upright, so from ahead and astern you see the pipe between two flanges
        o += crane_end(CX + 90 * g['sg'], 196, 130, CX + 150 * g['sg'], 90)
        return o
    v, g = std('ppl', face, wl=232, half=116, yd=196, yk=300, bilge=14, top='#1C3A4F', aft=not front, hw=180, tiers=4, th=22, whw=150, wing=110,
               fun=None, cross=36, cargo=cargo, bulb=None, thr=((250, 60),), anch=(210, 70), name='PIPE LAYER',
               props=((-50, 276, 20), (50, 276, 20)), rudders=(), lb='davit')
    v.add(THRUSTERS if front else ''.join(nozzle_end(CX + s2 * 50, 276, 20) for s2 in (-1, 1)))
    if front:
        v.add(helideck_end(CX, g['wtop'] - 10, 170))
    S_(v, (2, CX - 65 * g['sg'] - 44, 104, 88, 90, [CX - 98 * g['sg'], 130]),
       (4, CX + 90 * g['sg'] - (0 if g['sg'] > 0 else 60), 86, 66, 110, [CX + 150 * g['sg'], 126]),
       (1, CX - 32, 16, 64, 180, [CX + 26, 60]) if not front else None,
       (5, CX - 90, g['wtop'] - 14, 180, 196 - g['wtop'] + 14, [CX + 60, g['htop'] + 30]) if front else None)
    return v


both('pipelay', pipelay)


def wtiv(face):
    front = face == 'front'
    v = View('wti' + ('F' if front else 'R'), face, 226)
    legs = (CX - 150, CX + 150)
    d = f'M{CX-170} 150 H{CX+170} V240 Q{CX+168} 268 {CX+140} 268 H{CX-140} Q{CX-168} 268 {CX-170} 240 Z'
    v.hull_d = d
    for x in legs:
        v.add(lattice_end(x - 18, x + 18, 4, 270))
    v.add(f'<path d="{d}" fill="#E2B13C"></path><path d="{d}" fill="#1C3A4F" clip-path="url(#bw{v.k})"></path><path d="{d}" fill="none" {S} stroke-width="1.6"></path>')
    v.add(''.join(f'<path d="M{x-28} 268 H{x+28} L{x+20} 290 H{x-20} Z" fill="#4A5A66" {S} stroke-width="1.4"></path>' for x in legs))
    for x in legs:
        v.add(f'<rect x="{x-30}" y="116" width="60" height="34" fill="#8E9CA5" {S} stroke-width="1.5"></rect><path d="M{x-30} 116 L{x+30} 150 M{x+30} 116 L{x-30} 150" stroke="#4A5A66"></path>')
    if front:
        v.add(f'<rect x="{CX-80}" y="70" width="160" height="80" fill="#F3F0E8" {S} stroke-width="1.5"></rect>' + ''.join(f'<rect x="{x}" y="{y}" width="12" height="8" fill="#1C3A4F"></rect>' for y in (86, 104, 122) for x in range(CX - 70, CX + 70, 22)))
        v.add(f'<rect x="{CX-80}" y="50" width="160" height="20" fill="#F3F0E8" {S} stroke-width="1.5"></rect><rect x="{CX-74}" y="54" width="148" height="9" fill="#1C3A4F"></rect>' + helideck_end(CX, 38, 190))
        v.add(tunnel(CX, 240, 60, 8))
        v.add(foam_bow(CX, 226, 170))
    else:
        v.add(f'<rect x="{CX+52}" y="120" width="32" height="30" rx="4" fill="#F3F0E8" {S} stroke-width="1.2"></rect><rect x="{CX-50}" y="58" width="22" height="92" fill="#F3F0E8" {S} stroke-width="1.2"></rect>')
        v.add(''.join(f'<ellipse cx="{CX-104+i*20}" cy="130" rx="8" ry="20" fill="#F3F0E8" {S} stroke-width="1"></ellipse>' for i in range(3)))
        x = CX - 150
        v.add(f'<rect x="{x-36}" y="86" width="72" height="30" fill="#E2B13C" {S} stroke-width="1.5"></rect><line x1="{x}" y1="96" x2="{x+260}" y2="10" stroke="{N}" stroke-width="9"></line><line x1="{x}" y1="96" x2="{x+260}" y2="10" stroke="#E2B13C" stroke-width="6"></line>')
        v.add(''.join(f'<rect x="{CX+s2*60-14}" y="268" width="28" height="12" rx="6" fill="#6F7F89" {S} stroke-width="1"></rect>' + prop_end(CX + s2 * 60, 288, 10) for s2 in (-1, 1)))
        v.add(foam_stern(CX, 226, 170))
    v.add(v.sides())
    S_(v, (1, CX + 132, 4, 36, 110, [CX + 150, 60]),
       (2, CX - 178, 266, 56, 26, [CX - 150, 300]),
       (3, CX + 120, 116, 60, 34, [CX + 150, 133]),
       (8, CX - 80, 70, 160, 80, [CX + 50, 110]) if front else None,
       (9, CX - 95, 30, 190, 22, [CX + 86, 34]) if front else None,
       (11, CX - 60, 230, 120, 20, [CX + 50, 240]) if front else None,
       (4, CX - 186, 10, 300, 106, [CX - 60, 50]) if not front else None,
       (6, CX - 52, 56, 26, 94, [CX - 39, 104]) if not front else None,
       (5, CX - 114, 108, 60, 42, [CX - 84, 134]) if not front else None,
       (7, CX + 50, 118, 36, 32, [CX + 68, 134]) if not front else None,
       (10, CX - 76, 266, 152, 34, [CX + 60, 306]) if not front else None)
    return v


both('wtiv', wtiv)

# ================================================================= SMALL CRAFT
def pilotboat(face):
    front = face == 'front'
    v, g = std('plt', face, wl=236, half=80, yd=176, yk=272, bilge=26, dr=26, flare=8, aft=True, hw=120, tiers=0, th=1, hb=176, whw=124, wing=64, whh=56,
               fun=None, cross=None, bulb=None, anch=None, name='PILOT', props=((-26, 258, 12), (26, 258, 12)), rudders=((-26, 240, 270, 6), (26, 240, 270, 6)))
    v.add(f'<path d="M{CX-64} 176 L{CX-60} 120 H{CX+60} L{CX+64} 176 Z" fill="#E07B2A" {S} stroke-width="1.5"></path>')
    v.add(f'<path d="M{CX-56} 128 H{CX+56} L{CX+58} 150 H{CX-58} Z" fill="#1C3A4F"></path>' if front else ''.join(f'<rect x="{x}" y="128" width="18" height="18" fill="#1C3A4F"></rect>' for x in (CX - 46, CX - 9, CX + 28)))
    v.add(f'<rect x="{CX-60}" y="116" width="120" height="5" fill="#4A5A66"></rect>' + rail(CX - 56, CX + 56, 116, 10))
    v.add(f'<line x1="{CX}" y1="106" x2="{CX}" y2="74" stroke="{N}" stroke-width="2.4"></line><rect x="{CX-20}" y="76" width="40" height="4" rx="2" fill="#F3F0E8" {S} stroke-width=".8"></rect>')
    v.add(f'<rect x="{CX+40*g["sg"]-2}" y="104" width="4" height="6" fill="#4A5A66"></rect><path d="M{CX+40*g["sg"]-6} 104 h12 l-2 -6 h-8 Z" fill="#FFF6C9" {S} stroke-width=".8"></path>')
    v.add(f'<path d="M{CX-90} 172 Q{CX-92} 180 {CX-88} 186 M{CX+90} 172 Q{CX+92} 180 {CX+88} 186" stroke="#0B2233" stroke-width="12" stroke-linecap="round" fill="none"></path>')
    if front:
        v.add(rail(CX - 80, CX + 80, 162, 14))
        v.add(f'<text x="{CX}" y="166" text-anchor="middle" fill="#FFFFFF" font-family="Archivo, sans-serif" font-weight="800" font-size="13" letter-spacing="3">PILOT</text>')
    else:
        v.add(f'<rect x="{CX-50}" y="196" width="100" height="6" fill="#8E9CA5" {S} stroke-width="1"></rect>' + ''.join(f'<line x1="{x}" y1="202" x2="{x}" y2="228" stroke="#E2B13C" stroke-width="1.2"></line>' for x in range(CX - 40, CX + 44, 10)))
    S_(v, (6, CX - 64, 118, 128, 58, [CX - 40, 140]),
       (8, CX - 22, 70, 44, 14, [CX + 30, 76]),
       (7, CX + 40 * g['sg'] - 8, 96, 16, 14, [CX + 52 * g['sg'], 100]),
       (3, CX - 100, 166, 20, 26, [CX - 108, 180]),
       (4, CX - 80, 140, 160, 26, [CX + 70, 150]) if front else None,
       (5, CX - 56, 104, 112, 14, [CX - 50, 104]),
       (11, CX - 50, 194, 100, 36, [CX + 40, 214]) if not front else None,
       (10, CX - 40, 186, 80, 20, [CX, 196]) if not front else None,
       (1, CX + 12, 244, 28, 28, [CX + 40, 274]) if not front else None,
       (2, CX - 30, 238, 8, 34, [CX - 26, 284]) if not front else None)
    return v


both('pilotboat', pilotboat)


def sarboat(face):
    front = face == 'front'
    v, g = std('sar', face, wl=240, half=76, yd=180, yk=272, bilge=26, dr=24, flare=6, hw=110, tiers=0, th=1, hb=180, whw=112, wing=58, whh=1,
               fun=None, cross=None, bulb=None, anch=None, name='', props=(), rudders=())
    v.add(f'<path d="M{CX-58} 180 L{CX-56} 118 Q{CX-50} 104 {CX-30} 102 H{CX+30} Q{CX+50} 104 {CX+56} 118 L{CX+58} 180 Z" fill="#E07B2A" {S} stroke-width="1.5"></path>')
    v.add(f'<path d="M{CX-48} 114 H{CX+48} L{CX+50} 136 H{CX-50} Z" fill="#1C3A4F"></path>' if front else ''.join(f'<circle cx="{x}" cy="150" r="6" fill="#1C3A4F"></circle>' for x in (CX - 24, CX, CX + 24)))
    v.add(f'<path d="M{CX-36} 102 L{CX-30} 84 H{CX+30} L{CX+36} 102 Z" fill="#E07B2A" {S} stroke-width="1.2"></path>')
    v.add(f'<line x1="{CX}" y1="84" x2="{CX}" y2="44" stroke="{N}" stroke-width="2.4"></line><rect x="{CX-17}" y="56" width="34" height="4" rx="2" fill="#F3F0E8" {S} stroke-width=".8"></rect><rect x="{CX-4}" y="36" width="8" height="8" rx="2" fill="#3F7FD0" {S} stroke-width=".8"></rect>')
    v.add(f'<rect x="{CX-24*g["sg"]-2}" y="78" width="4" height="6" fill="#4A5A66"></rect><path d="M{CX-24*g["sg"]-6} 78 h12 l-2 -6 h-8 Z" fill="#FFF6C9" {S} stroke-width=".8"></path>')
    v.add(f'<path d="M{CX-82} 178 Q{CX-84} 184 {CX-80} 190 M{CX+82} 178 Q{CX+84} 184 {CX+80} 190" stroke="#0B2233" stroke-width="9" stroke-linecap="round" fill="none"></path>')
    if not front:
        v.add(''.join(f'<circle cx="{CX+s2*30}" cy="232" r="11" fill="#8E9CA5" {S} stroke-width="1.2"></circle><circle cx="{CX+s2*30}" cy="232" r="5" fill="#3B4650"></circle>' for s2 in (-1, 1)))
        v.add(f'<rect x="{CX-6}" y="164" width="12" height="16" fill="#3B4650" {S} stroke-width=".8"></rect>')
        v.add(rail(CX - 74, CX + 74, 180, 12))
    S_(v, (3, CX - 58, 100, 116, 80, [CX + 40, 160]),
       (6, CX - 36, 82, 72, 20, [CX + 44, 90]),
       (8, CX - 18, 50, 36, 14, [CX + 28, 58]),
       (9, CX - 6, 32, 12, 14, [CX - 18, 38]),
       (7, CX - 24 * g['sg'] - 8, 70, 16, 14, [CX - 40 * g['sg'], 72]),
       (11, CX - 92, 174, 18, 22, [CX - 100, 186]),
       (1, CX - 44, 220, 88, 26, [CX - 46, 254]) if not front else None,
       (10, CX - 8, 160, 16, 20, [CX, 172]) if not front else None)
    return v


both('sarboat', sarboat)


def motoryacht(face):
    front = face == 'front'
    v, g = std('myt', face, wl=246, half=84, yd=176, yk=268, bilge=26, dr=24, flare=6, top='#F3F0E8', bottom='#1C3A4F', hw=150, tiers=0, th=1, hb=176,
               whw=1, wing=1, whh=1, fun=None, cross=None, bulb=None, anch=None, name='SEA SPIRIT', props=((-24, 262, 10), (24, 262, 10)),
               rudders=((-24, 250, 272, 5), (24, 250, 272, 5)))
    v.add(f'<path d="M{CX-72} 176 L{CX-70} 124 H{CX+70} L{CX+72} 176 Z" fill="#F3F0E8" {S} stroke-width="1.5"></path>')
    v.add(f'<path d="M{CX-64} 132 H{CX+64} L{CX+66} 160 H{CX-66} Z" fill="#1C3A4F"></path>')
    v.add(f'<path d="M{CX-56} 124 L{CX-52} 98 H{CX+52} L{CX+56} 124 Z" fill="#F3F0E8" {S} stroke-width="1.4"></path><rect x="{CX-60}" y="70" width="120" height="6" fill="#F3F0E8" {S} stroke-width="1"></rect>'
          f'<path d="M{CX-52} 76 V98 M{CX+52} 76 V98" stroke="#4A5A66" stroke-width="2"></path><path d="M{CX-30} 98 L{CX-26} 86 H{CX+26} L{CX+30} 98" fill="#7FA9C0" {S} stroke-width=".8"></path>')
    v.add(f'<path d="M{CX-30} 70 L{CX-24} 46 H{CX+24} L{CX+30} 70" fill="none" stroke="#F3F0E8" stroke-width="5"></path><path d="M{CX-30} 70 L{CX-24} 46 H{CX+24} L{CX+30} 70" fill="none" stroke="#0B2233" stroke-width="1"></path>'
          f'<rect x="{CX-16}" y="38" width="32" height="4" rx="2" fill="#F3F0E8" {S} stroke-width=".8"></rect>' + dome(CX + 20, 46, 6))
    v.add(''.join(f'<rect x="{CX+s2*56-16}" y="196" width="32" height="7" rx="3.5" fill="#1C3A4F"></rect>' for s2 in (-1, 1)))
    if front:
        v.add(f'<path d="M{CX-60} 206 Q{CX-70} 230 {CX-74} 244 M{CX+60} 206 Q{CX+70} 230 {CX+74} 244" fill="none" stroke="#0B2233" stroke-opacity=".35" stroke-width="1.4"></path>')
        v.add(tunnel(CX, 226, 40, 6) + anchor(CX, 186, .9))
    else:
        v.add(f'<rect x="{CX-92}" y="232" width="184" height="6" fill="#B7A88C" {S} stroke-width="1"></rect><rect x="{CX-44}" y="200" width="88" height="28" fill="none" stroke="#F3F0E8" stroke-width="1.4" stroke-dasharray="5 3"></rect>')
    S_(v, (3, CX - 60, 66, 120, 32, [CX - 46, 84]),
       (4, CX - 70, 124, 140, 52, [CX + 50, 168]) if not front else None,
       (5, CX - 66, 128, 132, 34, [CX + 50, 146]) if front else None,
       (8, CX - 30, 34, 60, 36, [CX - 28, 44]),
       (6, CX + 38, 192, 36, 14, [CX + 56, 214]),
       (13, CX - 76, 204, 20, 42, [CX - 84, 226]) if front else None,
       (9, CX - 40, 218, 80, 16, [CX + 30, 226]) if front else None,
       (12, CX - 10, 180, 20, 26, [CX - 18, 192]) if front else None,
       (11, CX - 92, 230, 184, 10, [CX - 76, 222]) if not front else None,
       (10, CX - 44, 198, 88, 30, [CX, 214]) if not front else None,
       (1, CX + 10, 252, 28, 22, [CX + 40, 272]) if not front else None,
       (2, CX - 28, 248, 8, 26, [CX - 24, 288]) if not front else None)
    return v


both('motoryacht', motoryacht)


def fireboat(face):
    front = face == 'front'

    def spray(x, y, dx, h):
        return (f'<path d="M{x} {y} Q{x+dx*.5} {y-h} {x+dx} {y+80}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity=".85" stroke-dasharray="14 6"></path>'
                f'<path d="M{x} {y} Q{x+dx*.5} {y-h} {x+dx} {y+80}" fill="none" stroke="#BFE0EE" stroke-width="2" stroke-linecap="round"></path>')
    v, g = std('fib', face, wl=240, half=86, yd=176, yk=272, bilge=26, dr=20, top='#B8241A', bottom='#1C3A4F', hw=130, tiers=2, th=22, whw=120, wing=70, whh=28,
               fun=None, cross=34, bulb=None, anch=(192, 50), name='FIREFLY', props=((-32, 260, 13), (32, 260, 13)), rudders=((-32, 246, 276, 6), (32, 246, 276, 6)))
    v.add(f'<g fill="#7FB8D9">' + ''.join(f'<circle cx="{x}" cy="{g["htop"]-2}" r="2"></circle>' for x in range(CX - 60, CX + 64, 16)) + '</g>')
    tx = CX
    v.add(f'<path d="M{tx-12} {g["wtop"]} L{tx-8} 50 H{tx+8} L{tx+12} {g["wtop"]} Z" fill="#B8241A" {S} stroke-width="1.2"></path>' if False else '')
    v.add(f'<rect x="{tx-6}" y="30" width="12" height="{g["wtop"]-30}" fill="#B8241A" {S} stroke-width="1"></rect><path d="M{tx} 30 L{tx+30*g["sg"]*-1} 20" stroke="#C9A34E" stroke-width="5"></path>' + spray(tx - 30 * g['sg'], 20, -260 * g['sg'], 40))
    if front:
        v.add(f'<path d="M{CX+30} 176 V164 L{CX+44} 156" stroke="#C9A34E" stroke-width="5" fill="none"></path>' + spray(CX + 44, 156, 220, 20))
    S_(v, (11, CX - 60, g['wtop'], 120, 28, [CX + 40, g['wtop'] + 14]),
       (1, tx - 24, 14, 48, g['wtop'] - 14, [tx - 24 * g['sg'], 62]),
       (7, CX - 65, g['htop'] - 6, 130, 8, [CX + 70, g['htop'] - 2]),
       (2, CX + 24, 150, 26, 28, [CX + 30, 186]) if front else None,
       (9, CX + 16, 244, 32, 32, [CX + 62, 272]) if not front else None,
       (10, CX - 36, 244, 8, 32, [CX - 32, 292]) if not front else None)
    return v


both('fireboat', fireboat)


def pushboat(face):
    front = face == 'front'
    v = View('psh' + ('F' if front else 'R'), face, 240)
    cx = CX
    if front:
        # we look at the bow of the barge; the push boat's wheelhouse rises behind it
        d = f'M{cx-120} 196 H{cx+120} V262 H{cx-120} Z'
        v.hull_d = d
        v.add(f'<rect x="{cx-8}" y="70" width="16" height="126" fill="#8E9CA5" {S} stroke-width="1"></rect>')
        v.add(f'<rect x="{cx-60}" y="40" width="120" height="34" fill="#F3F0E8" {S} stroke-width="1.5"></rect><path d="M{cx-54} 46 H{cx+54} L{cx+52} 62 H{cx-52} Z" fill="#1C3A4F"></path><rect x="{cx-64}" y="36" width="128" height="5" fill="#4A5A66"></rect>')
        v.add(f'<line x1="{cx}" y1="36" x2="{cx+14}" y2="10" stroke="{N}" stroke-width="2.2"></line><rect x="{cx-2}" y="10" width="30" height="4" rx="2" fill="#F3F0E8" {S} stroke-width=".8"></rect>')
        v.add(f'<path d="M{cx-118} 196 Q{cx-80} 150 {cx-20} 160 Q{cx+40} 146 {cx+118} 170 V196 Z" fill="#2B2A28" {S} stroke-width="1"></path>')
        v.add(f'<path d="{d}" fill="#1C3A4F"></path><path d="{d}" fill="#7A2E1F" clip-path="url(#bw{v.k})"></path><path d="{d}" fill="none" {S} stroke-width="1.6"></path>')
        v.add(f'<rect x="{cx-120}" y="190" width="240" height="8" fill="#4A5A66" {S} stroke-width="1"></rect>')
        v.add(foam_bow(cx, 240, 120))
        S_(v, (11, cx - 120, 196, 240, 66, [cx - 80, 226]), (12, cx - 118, 146, 236, 50, [cx + 60, 172]),
           (3, cx - 60, 36, 120, 38, [cx - 40, 56]), (4, cx - 8, 74, 16, 70, [cx - 22, 110]), (5, cx - 4, 4, 34, 32, [cx + 40, 12]))
    else:
        d = f'M{cx-80} 200 H{cx+80} V246 Q{cx+78} 262 {cx+60} 262 H{cx-60} Q{cx-78} 262 {cx-80} 246 Z'
        v.hull_d = d
        v.add(f'<rect x="{cx-120}" y="170" width="240" height="30" fill="#2B2A28" {S} stroke-width="1"></rect><rect x="{cx-120}" y="196" width="240" height="40" fill="#1C3A4F" {S} stroke-width="1.2"></rect>')
        v.add(f'<rect x="{cx-70}" y="150" width="140" height="50" fill="#F3F0E8" {S} stroke-width="1.5"></rect>' + ''.join(f'<rect x="{x}" y="164" width="12" height="9" fill="#1C3A4F"></rect>' for x in range(cx - 60, cx + 60, 22)))
        v.add(f'<rect x="{cx-8}" y="70" width="16" height="80" fill="#8E9CA5" {S} stroke-width="1"></rect>')
        v.add(f'<rect x="{cx-60}" y="40" width="120" height="34" fill="#F3F0E8" {S} stroke-width="1.5"></rect>' + ''.join(f'<rect x="{x}" y="48" width="18" height="14" fill="#1C3A4F"></rect>' for x in (cx - 46, cx - 9, cx + 28)) + f'<rect x="{cx-64}" y="36" width="128" height="5" fill="#4A5A66"></rect>')
        v.add(f'<line x1="{cx}" y1="36" x2="{cx+14}" y2="10" stroke="{N}" stroke-width="2.2"></line><rect x="{cx-2}" y="10" width="30" height="4" rx="2" fill="#F3F0E8" {S} stroke-width=".8"></rect>')
        v.add(f'<path d="{d}" fill="#1C3A4F"></path><path d="{d}" fill="#7A2E1F" clip-path="url(#bw{v.k})"></path><path d="{d}" fill="none" {S} stroke-width="1.6"></path>')
        v.add(rail(cx - 76, cx + 76, 200, 10))
        for x in (cx - 44, cx, cx + 44):
            v.add(f'<path d="M{x-16} 262 Q{x} 238 {x+16} 262" fill="#0B2233" fill-opacity=".35"></path>' + prop_end(x, 252, 10))
        for x in (cx - 56, cx - 32, cx - 12, cx + 12, cx + 32, cx + 56):
            v.add(rudder_end(x, 246, 270, 4))
        v.add(foam_stern(cx, 240, 80))
        S_(v, (3, cx - 60, 36, 120, 38, [cx - 40, 56]), (4, cx - 8, 74, 16, 76, [cx - 22, 110]), (5, cx - 4, 4, 34, 32, [cx + 40, 12]),
           (10, cx - 70, 150, 140, 50, [cx + 50, 186]), (11, cx - 120, 196, 40, 40, [cx - 100, 216]), (12, cx - 120, 166, 40, 30, [cx - 100, 180]),
           (8, cx - 56, 240, 112, 24, [cx + 66, 252]), (7, cx + 8, 244, 54, 28, [cx + 44, 282]), (6, cx - 60, 244, 52, 28, [cx - 44, 282]))
    v.add(v.sides())
    return v


both('pushboat', pushboat)

DOTFIX = {
    ('cattle', 'rear', 3): [440, 100], ('yacht', 'front', 6): [520, 227], ('yacht', 'rear', 6): [520, 227],
    ('tug', 'rear', 4): [418, 192], ('icebreaker', 'rear', 5): [566, 128],
    ('frigate', 'front', 5): [486, 60], ('frigate', 'rear', 5): [486, 60],
    ('cutterdredger', 'front', 3): [478, 170], ('pctc', 'rear', 8): [520, 48], ('research', 'rear', 15): [540, 96],
    ('pilotboat', 'front', 5): [450, 112], ('pilotboat', 'rear', 5): [550, 112],
    ('sarboat', 'rear', 6): [470, 92], ('sarboat', 'rear', 7): [528, 80], ('sarboat', 'rear', 8): [506, 58],
}


def emit():
    svgs, data = {}, {}
    for sid, faces in ALL.items():
        for face, v in faces.items():
            for sp in v.spots:
                if (sid, face, sp[0]) in DOTFIX:
                    sp[6] = DOTFIX[(sid, face, sp[0])]
            svgs[sid + ('F' if face == 'front' else 'R')] = v.svg()
        data[sid] = {face: v.spots for face, v in faces.items()}
    return svgs, data


if __name__ == '__main__':
    svgs, data = emit()
    json.dump({'svgs': svgs, 'data': data}, open(os.path.join(_HERE, 'out', 'views2.json'), 'w'))
    print(len(svgs), 'views')
