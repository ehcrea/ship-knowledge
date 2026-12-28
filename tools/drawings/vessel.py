"""What the drawing scripts of new vessels share: the hull formula of m3d/kit.js, and putting a vessel into the page.

Used by rotorship.py and usv.py. Form(...) gives the same hull as form({...}) in kit.js, so the drawings and the 3D model agree.
"""
import json
import re

from hydroferry import tidy
from submersible import F, P


class Form:
    def __init__(s, L, B, D, T, top, bulb=None, ap=None, xb=(.79, .83), xr=(.35, .2), pe=1, tw=None, zs=None):
        s.L, s.B, s.D, s.T, s.H, s.top = L, B, D, T, B / 2, top; s.e = e = B / 32.2; s.v = v = T / 14.2
        s.bl, s.br = (0, 0) if bulb == 0 else bulb or (8 * e, 2.9 * e); s.xf = L - 9.5 * e; s.ap = ap or 9.5 * e; s.xb, s.xr, s.pe, s.tw, s.zs = xb, xr, pe, tw or s.H * .86, zs or 4.6 * v

    def ent(s, z):
        z1 = 11 * s.v; c = lambda a: max(0, min(1, a)); q = c(z / z1)
        return s.xf + 2.5 * s.e * q * q * (3 - 2 * q) if z < z1 else s.xf + 2.5 * s.e + 7 * s.e * ((z - z1) / (s.top - z1)) ** 1.9

    def stem(s, z):
        t = .4 * s.T; b = 1 - ((z - t) / (t if z < t else .35 * s.T)) ** 2 if s.bl else -1
        return max(s.ent(z), s.xf + s.bl * b ** .5 if b > 0 else 0)

    def aft(s, z):
        v = s.v
        return s.ap + 3.5 * s.e * (1 - min(1, z / (3 * v))) ** 2 if z < 9.6 * v else s.ap * (1 - (z / v - 9.6) / 2.4) if z < 12 * v else 0

    def deck(s, x, z=None):
        """half breadth above the water, at the height z"""
        z = s.D if z is None else z; h = min(1, z / s.D); x1 = s.L * (s.xb[0] + (s.xb[1] - s.xb[0]) * h); x0 = s.L * (s.xr[0] + (s.xr[1] - s.xr[0]) * min(1, z / (16 * s.v)))
        if x > x1:
            return s.H * max(0, 1 - max(0, min(1, (x - x1) / (s.ent(z) - x1))) ** ((1.9 + .8 * h) * s.pe)) ** (.95 - .42 * h)
        if x < x0:
            a = s.tw * (1 - (1 - max(0, min(1, (z / s.v - 12) / 7))) ** 2.4) ** .6; q = max(0, min(1, (x - s.aft(z)) / (x0 - s.aft(z)))); w = max(0, min(1, (z / s.v - 2) / 9)); w = w * w * (3 - 2 * w)
            return a + (s.H - a) * ((1 - w) * q * q * (3 - 2 * q) + w * (1 - (1 - q) ** 3.2))
        return s.H

    def side(s, X, Y, fx, fz, n=9):
        """the outline from the side: the stern, the keel, the bow up to fz and the raised deck forward of fx"""
        v = s.v; zs = [s.D, 12 * v, 9.6 * v, 9.59 * v, 3 * v, 1.5 * v, 0]; p = [(s.aft(z), z) for z in zs] + [(s.stem(s.top * i / (2 * n)), s.top * i / (2 * n)) for i in range(0, 2 * n + 1)]
        p = [q for q in p if q[1] <= fz] + [(s.stem(fz), fz), (fx + 1, fz), (fx, s.D)]
        return 'M' + ' L'.join(f'{F(X(x))} {F(Y(z))}' for x, z in p) + ' Z'

    def plan(s, X, V, x0, x1, z, n=14, inset=0):
        """the outline of a deck from above, from x0 to x1"""
        xs = [x0 + (x1 - x0) * (1 - (1 - i / n) ** 1.7) for i in range(n + 1)] if x0 > s.L / 2 else [x0 + (s.L * .2 - x0) * (i / 5) ** 1.5 for i in range(6)] + [s.L * s.xb[1]] + [s.L * s.xb[1] + (x1 - s.L * s.xb[1]) * (1 - (1 - i / n) ** 1.7) for i in range(1, n + 1)]
        q = [(x, max(0, s.deck(x, z) - inset)) for x in xs]
        return 'M' + ' L'.join(f'{F(X(x))} {F(V(y))}' for x, y in q) + ' L' + ' L'.join(f'{F(X(x))} {F(V(-y))}' for x, y in q[::-1]) + ' Z'


def install(ID, views, boxes, o):
    """views: {'': side, 'F': front, 'R': rear, 'T': top}; boxes: the same order, [number, x, y, w, h, [dot x, dot y]];
    o: names, texts, ch, group, label, title, kicker, intro, facts, length, before (the vessel it comes before), lesson [id, label], peel: the vessel in the list of peel levels it follows."""
    s = open(P, encoding='utf-8').read(); j = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); r = lambda q: [round(v) for v in q]
    s = re.sub(r'<sc-if value="\{\{is\.' + ID + r'[FRT]?\}\}".*?</sc-if>\n', '', s, flags=re.S); size = {}
    for face, body in views.items():
        lab = ''
        if face:                                                               # the label with the name of the view, as on every ship
            i = s.index('{{is.minehunter' + face + '}}'); q = s[i:s.index('</sc-if>', i)]; a = max(q.rfind('<g pointer-events="none"', 0, q.index('%s VIEW</text>' % {'F': 'FRONT', 'R': 'REAR', 'T': 'TOP'}[face])), 0); lab = q[a:q.index('</g>', q.index(' VIEW</text>')) + 4]
        g = f'<svg {"class=" + chr(34) + "sk-turn" + chr(34) + " " if face else ""}viewBox="{"220 0 560 340" if face in ("F", "R") else "0 0 1000 340"}" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">{tidy(body)}{lab}</svg>'
        a = s.index('<sc-if value="{{is.fastcat}}"'); s = s[:a] + f'<sc-if value="{{{{is.{ID}{face}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{g}\n</sc-if>\n' + s[a:]; size[face or 'side'] = len(g)
    S, fr, re_, tp = boxes; view = lambda q: [[n, *r((x, y, w, h)), None, r(d)] for n, x, y, w, h, d in q]; q = lambda v: json.dumps(v, ensure_ascii=False)
    entry = (f"{{ id: '{ID}', /*views*/views: " + '{"front":' + j(view(fr)) + ',"rear":' + j(view(re_)) + ',"top":' + j(view(tp)) + "},/*end*/ group: '" + o['group'] + f"', label: {q(o['label'])}, title: {q(o['title'])}, kicker: {q(o['kicker'])},\n  intro: {q(o['intro'])},\n  facts: {q(o['facts'])},\n  list: {q(o['names'])},\n  spots: [\n"
             + ',\n'.join('  ' + j([n, o['ch'][n - 1], *r((x, y, w, h)), o['texts'][n - 1], r(d)]) for n, x, y, w, h, d in S) + '] },\n')
    s = re.sub(r"\{ id: '" + ID + r"', /\*views\*/.*?\] \},\n", '', s, flags=re.S)
    a = s.index("{ id: '" + o['before'] + "', /*views*/"); s = s[:a] + entry + s[a:]
    if f'{ID}: [{o["length"]}]' not in s:
        les, lab = o['lesson']
        for old, new in (('fastcat: [100],', f'fastcat: [100], {ID}: [{o["length"]}],'), (o['peel'], o['peel'] + f", '{ID}'"),
                         ("S.id === 'hydroferry', href:", f"S.id === '{ID}' || S.id === 'hydroferry', href: S.id === '{ID}' ? '#learn/{les}' :"),
                         ("S.id === 'hydroferry' ? t('How clean", f"S.id === '{ID}' ? t('{lab}') : S.id === 'hydroferry' ? t('How clean")):
            assert s.count(old) == 1, (old, s.count(old)); s = s.replace(old, new)
    open(P, 'w', encoding='utf-8').write(s); print(ID, size)
